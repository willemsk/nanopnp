"""The documentation's explainers: a study file, and the sweeps that solve what it declares."""

from __future__ import annotations

import hashlib
import math
from collections.abc import Collection, Hashable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import cached_property
from itertools import groupby, pairwise, product
from pathlib import Path
from typing import Final, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, UnknownNameError, listed
from nanopnp.core.hashing import content_hash, short
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.case import (
    CaseDocument,
    CaseValidationError,
    FieldValue,
    render_problems,
    validate_mapping,
)
from nanopnp.io.case_paths import substitute, value_at
from nanopnp.io.resolved import ResolvedCase
from nanopnp.io.switches import SWITCHES, conflicts, switch, switch_at
from nanopnp.physics.equations import Mark, SwitchableEquation, switchable
from nanopnp.physics.registry import TERMS_PATH, case_model, with_term
from nanopnp.pipeline.case import load_case, resolve
from nanopnp.pipeline.checks import PROTONATION_KEYS
from nanopnp.post.export import field_keys
from nanopnp.post.fields import FIELD_ALIASES
from nanopnp.sweep.document import Axis, SweepDocument
from nanopnp.sweep.plan import WARM_START_BARRIERS

__all__ = [
    "STUDY_SCHEMA",
    "Compiled",
    "Job",
    "State",
    "Study",
    "StudySweep",
    "compiled",
    "dumped",
    "load_study",
    "pinned",
]

STUDY_SCHEMA: Final = "nanopnp/explainer/v0.1"

_CORRECTIONS = "electrolyte.corrections."
_STATE_LABEL = "nanopnp/explainer/state/v0.1"
_ROOT = "numerics.stabilisation"
"""A path no warm start crosses, set to its own value to start each of an axis's points alone."""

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


Settings = Mapping[str, bool]


@dataclass(frozen=True)
class State:
    """One case that a study solves, or gives the reason why it does not.

    Parameters
    ----------
    point
        The index of its point of the axes.
    settings
        Each switch on or off. One that changes nothing here is as the base case has it.
    assignments
        What is laid over the base case, by path.
    claim
        The index of the claim whose group it stands for or samples.
    sample
        Whether it is solved only to test its claim.
    refused
        Why the case is not solved: a check refuses it. Empty for one that is.
    """

    id: str
    point: int
    settings: Settings
    assignments: Mapping[str, FieldValue]
    claim: int | None = None
    sample: bool = False
    refused: str = ""


@dataclass(frozen=True)
class StudySweep:
    """An ordinary sweep that solves a part of a study's states.

    Parameters
    ----------
    fixed
        What ``base`` sets of the states' assignments, which no axis varies.
    parents
        For each state by its id, the one whose solution its solve starts from, where the axes do
        not say it.
    """

    name: str
    base: CaseDocument
    axes: tuple[Axis, ...]
    fixed: Mapping[str, FieldValue]
    states: Mapping[Hashable, State] = field(repr=False)
    parents: Mapping[str, str] = field(default_factory=dict, repr=False)

    def document(self, base: Path, workers: int) -> SweepDocument:
        """Return the sweep over the base case written at ``base``."""
        return SweepDocument(
            schema=SWEEP_SCHEMA, name=self.name, base=base, axes=list(self.axes), workers=workers
        )

    def state(self, assignments: Mapping[str, FieldValue]) -> State:
        """Return the state that a member with these assignments solved."""
        merged = {**self.fixed, **assignments}
        found = self.states.get(_key(merged))
        if found is None:
            merged.pop(_ROOT, None)
            found = self.states[_key(merged)]
        return found


@dataclass(frozen=True)
class Job:
    """One part of a study's computation: a point of its first axis, or its mesh check.

    Parameters
    ----------
    at
        The point of the first axis, or None for the mesh check.
    """

    name: str
    study: str
    at: int | None

    @property
    def mesh_check(self) -> bool:
        """Whether the job solves on the check's mesh."""
        return self.at is None


@dataclass(frozen=True)
class Compiled:
    """A study compiled against its base case.

    Parameters
    ----------
    points
        The points of the axes, the last axis fastest, each its assignments.
    equations
        The model's equations at each point, with the study's switches marked.
    states
        Every distinct state, in the order of the points.
    combinations
        For each point, the index in ``states`` of each combination of the switches. Bit ``k`` of
        a combination's number is set where the ``k``-th switch is off. A combination that the
        couplings do not admit has the state of the one that they turn it into.
    """

    study: Study
    base: CaseDocument
    points: tuple[Mapping[str, FieldValue], ...]
    equations: tuple[tuple[SwitchableEquation, ...], ...]
    states: tuple[State, ...]
    combinations: tuple[tuple[int, ...], ...]
    _outer: frozenset[str] = field(repr=False)

    @cached_property
    def _slow(self) -> int:
        # How many points share one value of the first axis, which the points vary slowest.
        return math.prod(len(axis.points()) for axis in self.study.axes[1:])

    def at(self, point: int, off: Collection[str] = ()) -> State:
        """Return the state of a point with the switches of ``off`` off and the others on."""
        number = sum(1 << self.study.keys.index(key) for key in off)
        return self.states[self.combinations[point][number]]

    def presets(self) -> dict[str, tuple[str, ...]]:
        """Return the switches that each preset turns off."""
        found: dict[str, tuple[str, ...]] = {}
        for name, preset in self.study.presets.items():
            off: set[str] = set()
            if isinstance(preset, Preset):
                off |= set(preset.without)
                if preset.corrections == "none":
                    off |= {key for key in self.study.keys if key.startswith(_CORRECTIONS)}
            closed = self.study.closed(off)
            found[name] = tuple(key for key in self.study.keys if key in closed)
        return found

    def jobs(self) -> tuple[Job, ...]:
        """Return the parts that a computation of the study is divided into."""
        name = self.study.name
        parts = range(len(self.points) // self._slow)
        return (
            *(Job(f"{name}-{index}", name, index) for index in parts),
            Job(f"{name}-mesh-check", name, None),
        )

    def solved(self, job: Job) -> tuple[State, ...]:
        """Return the states that a job solves."""
        if job.at is None:
            return self.chosen(self.study.mesh_check.of)
        return tuple(
            state
            for state in self.states
            if state.point // self._slow == job.at and not state.refused
        )

    def chosen(self, groups: Sequence[Group | Mapping[str, FieldValue]]) -> tuple[State, ...]:
        """Return the states of ``confirm:`` or of a mesh check, each once.

        A named group is taken at the ends of the axes; a point is taken with every switch on.
        """
        ends = [
            index
            for index, places in enumerate(
                product(*(range(len(axis.points())) for axis in self.study.axes))
            )
            if all(
                place in (0, len(axis.points()) - 1)
                for place, axis in zip(places, self.study.axes, strict=True)
            )
        ]
        found: dict[str, State] = {}
        for group in groups:
            if group == "presets":
                wanted = [(end, off) for off in self.presets().values() for end in ends]
            elif group == "each switch off":
                wanted = [(end, (key,)) for key in self.study.keys for end in ends]
            else:
                wanted = [(self._point(group), ())]
            for point, off in wanted:
                state = self.at(point, off)
                if not state.refused:
                    found.setdefault(state.id, state)
        return tuple(found.values())

    def _point(self, wanted: Mapping[str, FieldValue]) -> int:
        for index, point in enumerate(self.points):
            if dict(point) == dict(wanted):
                return index
        raise InvalidValueError(
            f"The study {self.study.name} has no point with {_worded(wanted)}. Name a value of "
            "each axis."
        )

    def sweeps(self, job: Job, *, base: CaseDocument | None = None) -> tuple[StudySweep, ...]:
        """Return the sweeps that solve a job's states, in the order in which they run.

        Whether a solve converges depends on where it starts. A group's first state is therefore
        reached along the study's first axis from the point where it starts, in a sweep that solves
        states of other jobs on its way.

        Parameters
        ----------
        base
            The case solved in place of the study's base, such as the pinned one.
        """
        states = self.solved(job)
        document = self.base if base is None else base
        if job.at is None:
            return self.near_sweeps(states, job.name, base=document)
        made: list[StudySweep] = []
        groups: dict[Hashable, list[State]] = {}
        samples: dict[int, list[State]] = {}
        for state in states:
            if state.sample and state.claim is not None:
                samples.setdefault(state.claim, []).append(state)
            else:
                groups.setdefault(self._outer_of(state), []).append(state)
        for held in groups.values():
            approach = self._approach(held, job.at)
            if len(approach) > 1:
                parents = {near.id: far.id for far, near in pairwise(approach)}
                name = f"{job.name}-{len(made)}"
                made.append(self.listed_sweep(approach, name, base=document, parents=parents))
            made.append(self._grid(held, f"{job.name}-{len(made)}", document))
        for held in samples.values():
            made.append(self.listed_sweep(held, f"{job.name}-{len(made)}", base=document))
        return tuple(made)

    def _approach(self, held: Sequence[State], at: int) -> list[State]:
        # The group's first state at each point of the first axis from where it starts to this one.
        if not self.study.axes:
            return []
        inner = 0
        for axis in self.study.axes[1:]:
            inner = inner * len(axis.points()) + axis.first()
        first = min(held, key=lambda state: sum(not on for on in state.settings.values()))
        off = [key for key, on in first.settings.items() if not on]
        begin = self.study.axes[0].first()
        step = 1 if at >= begin else -1
        found = [
            self.at(place * self._slow + inner, off) for place in range(begin, at + step, step)
        ]
        return [] if any(state.refused for state in found) else found

    def near_sweeps(
        self, states: Sequence[State], name: str, *, base: CaseDocument | None = None
    ) -> tuple[StudySweep, ...]:
        """Return sweeps over a few chosen states, each started from the one nearest to it.

        At each point of the axes that is the state with the most switches on, and that one
        starts from its like at the point before.
        """
        document = self.base if base is None else base
        groups: dict[Hashable, list[State]] = {}
        for state in sorted(states, key=lambda each: each.point):
            groups.setdefault(self._outer_of(state), []).append(state)
        made: list[StudySweep] = []
        for held in groups.values():
            parents: dict[str, str] = {}
            before: State | None = None
            for _, here in groupby(held, key=lambda state: state.point):
                first, *others = sorted(
                    here, key=lambda state: sum(not on for on in state.settings.values())
                )
                parents |= {state.id: first.id for state in others}
                if before is not None:
                    parents[first.id] = before.id
                before = first
            made.append(
                self.listed_sweep(held, f"{name}-{len(made)}", base=document, parents=parents)
            )
        return tuple(made)

    def retry(
        self,
        refused: Iterable[State],
        converged: Iterable[State],
        tried: Collection[tuple[str, str | None]],
        name: str,
        *,
        base: CaseDocument | None = None,
    ) -> StudySweep | None:
        """Return a sweep that solves refused states again, each from a solved one beside it.

        The start is a state at the same point that differs in one switch, or else the like of the
        refused one at the next point of an axis. A claim's sample starts from the state that
        stands for it, to which it converges only where the claim holds. A state without a start
        that is untried is left out.
        None where no state is left.

        Parameters
        ----------
        tried
            The starts already tried, as pairs of ids: the state's, and its start's.
        """
        solved = sorted(converged, key=lambda state: sum(not on for on in state.settings.values()))
        starts: dict[str, State] = {}
        parents: dict[str, str] = {}
        again: list[State] = []
        for state in refused:
            beside = [each for each in solved if self._one_switch_apart(state, each)]
            beside += [each for each in solved if self._one_point_apart(state, each)]
            if state.sample:
                off = [key for key, on in state.settings.items() if not on]
                beside = [each for each in solved if each.id == self.at(state.point, off).id]
            start = next((each for each in beside if (state.id, each.id) not in tried), None)
            if start is not None:
                starts[start.id] = start
                parents[state.id] = start.id
                again.append(state)
        if not again:
            return None
        document = self.base if base is None else base
        return self.listed_sweep([*starts.values(), *again], name, base=document, parents=parents)

    def _one_switch_apart(self, one: State, other: State) -> bool:
        return (
            one.point == other.point
            and self._outer_of(one) == self._outer_of(other)
            and sum(other.settings[key] != on for key, on in one.settings.items()) == 1
        )

    def _one_point_apart(self, one: State, other: State) -> bool:
        if one.settings != other.settings:
            return False
        apart, here, there = 0, one.point, other.point
        for axis in reversed(self.study.axes):
            here, at = divmod(here, len(axis.points()))
            there, to = divmod(there, len(axis.points()))
            apart += abs(at - to)
        return apart == 1

    def _outer_of(self, state: State) -> Hashable:
        return tuple((key, state.settings[key]) for key in self.study.keys if key in self._outer)

    def _together(self) -> list[tuple[str, ...]]:
        # The paths that each axis of the switches sets. The terms share one path, and coupled
        # switches one axis, because a product of theirs would hold the states that none reaches.
        groups = [{path} for path in (*self.study.paths, TERMS_PATH)]
        for each in self.study.couplings:
            tied = {
                TERMS_PATH if key in self.study.terms else key for key in (each.switch, *each.takes)
            }
            joined = tied.union(*(group for group in groups if group & tied))
            groups = [group for group in groups if not group & tied] + [joined]
        order = (*self.study.paths, TERMS_PATH)
        return sorted(
            (tuple(sorted(group, key=order.index)) for group in groups),
            key=lambda paths: order.index(paths[0]),
        )

    def _made(
        self, held: Sequence[State], name: str, base: CaseDocument, axes: Sequence[Axis]
    ) -> StudySweep:
        moved = {path for axis in axes for path in axis.paths()}
        fixed = {path: value for path, value in held[0].assignments.items() if path not in moved}
        states = {_key(state.assignments): state for state in held}
        return StudySweep(name, substitute(base, fixed), tuple(axes), fixed, states)

    def listed_sweep(
        self,
        held: Sequence[State],
        name: str,
        *,
        base: CaseDocument,
        parents: Mapping[str, str] | None = None,
    ) -> StudySweep:
        """Return one sweep over some states, each from the start that ``parents`` names by id."""
        # One axis of whole states. None starts from the one before it in the list.
        rooted = {_ROOT: value_at(base, _ROOT)}
        points = [{**rooted, **state.assignments} for state in held]
        axis = Axis(name="states", assignments=points)
        states = {_key(state.assignments): state for state in held}
        return StudySweep(name, base, (axis,), {}, states, parents or {})

    def _grid(self, held: Sequence[State], name: str, base: CaseDocument) -> StudySweep:
        # The product of the study's other axes and of the switches that are free in the group.
        axes: list[Axis] = []
        for number, axis in enumerate(self.study.axes[1:], start=1):
            points = axis.points()
            axes.append(
                Axis(
                    name=axis.path or f"axis-{number}",
                    assignments=[dict(each) for each in points],
                    origin=axis.first(),
                )
            )
        for paths in self._together():
            entries: dict[Hashable, dict[str, FieldValue]] = {}
            for state in held:
                entry = {
                    path: state.assignments[path] for path in paths if path in state.assignments
                }
                if entry:
                    entries.setdefault(_key(entry), entry)
            if len(entries) > 1:
                axes.append(Axis(name=paths[0], assignments=list(entries.values())))
        if math.prod(len(axis.points()) for axis in axes) != len(held):
            # A state of the product is refused before a solve, so the rest are listed.
            return self.listed_sweep(held, name, base=base)
        return self._made(held, name, base, axes)


def _key(assignments: Mapping[str, FieldValue]) -> Hashable:
    return content_hash(_STATE_LABEL, dict(assignments))


def _worded(assignments: Mapping[str, FieldValue]) -> str:
    return ", ".join(f"{path} = {value}" for path, value in assignments.items())


def _nearest(points: Sequence[Mapping[str, FieldValue]]) -> int:
    # A solve is easiest from the least value of one number, such as a bias of zero.
    values = [next(iter(point.values())) for point in points if len(point) == 1]
    if len(values) != len(points) or not all(isinstance(each, float | int) for each in values):
        return 0
    return min(range(len(values)), key=lambda index: abs(values[index]))


def _has(resolved: ResolvedCase, *, paths: Sequence[str] = (), terms: Sequence[str] = ()) -> bool:
    try:
        switchable(resolved, paths=paths, terms=terms)
    except UnknownNameError:
        return False
    return True


class _Point:
    # The study at one point of its axes: which switches change something, and what they set.
    def __init__(self, study: Study, base: CaseDocument, beside: Path, index: int) -> None:
        self.study, self.base, self.beside, self.index = study, base, beside, index
        self.laid = _points(study)[index]
        self.document = substitute(base, self.laid)
        resolved = resolve(self.document, base=beside)
        # The model of one point may lack a switch that another's has, as along an axis of models.
        paths = [path for path in study.paths if _has(resolved, paths=[path])]
        terms = [name for name in study.terms if _has(resolved, terms=[name])]
        self.equations = switchable(resolved, paths=paths, terms=terms)
        self.model = resolved.model
        self.listed = {term.name for term in resolved.declaration.kernel_terms}
        self.marks = {mark.id: mark for line in self.equations for mark in line.marks}
        self.of: dict[str, list[Mark]] = {
            key: [mark for mark in self.marks.values() if self._moves(key, mark)]
            for key in study.keys
        }

    def _moves(self, key: str, mark: Mark) -> bool:
        if mark.kind not in ("switch", "factor"):
            return False
        return mark.on == key if mark.path == TERMS_PATH else mark.path == key

    def base_value(self, key: str) -> bool:
        if key in self.study.terms:
            return key in self.listed
        value = value_at(self.document, key)
        marks = self.of[key]
        return value != marks[0].off if marks else bool(value)

    def _true(self, path: str, settings: Settings) -> bool:
        return settings[path] if path in settings else bool(value_at(self.document, path))

    def _in_force(self, mark: Mark, settings: Settings) -> bool:
        if not all(self._true(path, settings) for path in mark.needs):
            return False
        if mark.path is None:
            return True
        if mark.path == TERMS_PATH:
            return settings.get(str(mark.on), mark.on in self.listed)
        if mark.path in settings:
            return settings[mark.path]
        return bool(value_at(self.document, mark.path) != mark.off)

    def _changes(self, key: str, settings: Settings) -> bool:
        return any(
            any(self._in_force(self.marks[each], settings) for each in mark.within)
            if mark.kind == "factor"
            else all(self._true(path, settings) for path in mark.needs)
            for mark in self.of[key]
        )

    def folded(self, off: Collection[str]) -> tuple[dict[str, bool], frozenset[str]]:
        # The settings with each switch that changes nothing as the base has it, and the others.
        raw = {key: key not in off for key in self.study.keys}
        live = frozenset(key for key in raw if self._changes(key, raw))
        settings = {key: raw[key] if key in live else self.base_value(key) for key in raw}
        for key in raw:
            record = switch_at(key)
            if key in live or record is None or not record.requires:
                continue
            # The base has it on, and what it requires is off, so on is no case at all.
            if not all(self._true(path, raw) for path in self._required(key)):
                settings[key] = False
        return settings, live

    def _required(self, key: str) -> tuple[str, ...]:
        record = switch_at(key)
        names = {relation.switch for relation in record.requires} if record is not None else set()
        return tuple(each.path for each in SWITCHES if each.name in names)

    def assignments(self, settings: Settings, live: Collection[str]) -> dict[str, FieldValue]:
        found = dict(self.laid)
        for key in self.study.paths:
            if key in live or settings[key] != self.base_value(key):
                marks = self.of[key]
                on, off = (marks[0].on, marks[0].off) if marks else (True, False)
                found[key] = on if settings[key] else off
        if any(key in live for key in self.study.terms):
            terms: Sequence[str] | None = self.document.physics.terms
            for name in self.study.terms:
                if name in live:
                    terms = with_term(self.model, terms, name, kept=settings[name])
            found[TERMS_PATH] = None if terms is None else list(terms)
        return found

    def refusal(self, assignments: Mapping[str, FieldValue]) -> str:
        # Why a check refuses the case before it is solved, or nothing.
        try:
            document = substitute(self.base, assignments)
            values = {record.name: bool(value_at(document, record.path)) for record in SWITCHES}
            broken = conflicts(values)
            if broken:
                return " ".join(
                    f"{switch(each.switch).path} {each.kind} {switch(each.other).path}: {each.why}."
                    for each in broken
                )
            resolve(document, base=self.beside)
        except (CaseValidationError, InvalidValueError) as error:
            return str(error)
        return ""


def _points(study: Study) -> tuple[Mapping[str, FieldValue], ...]:
    return tuple(
        {path: value for part in parts for path, value in part.items()}
        for parts in product(*(axis.points() for axis in study.axes))
    )


def _spread(pool: Sequence[Settings], held: Sequence[Settings], count: int) -> list[Settings]:
    # ``count`` of the pool, each as far as it can be from those chosen before, so that every
    # switch the claim leaves out is tried. A tie goes by the settings' digest.
    chosen: list[Settings] = []
    left = sorted(pool, key=lambda each: content_hash(_STATE_LABEL, dict(each)))
    while left and len(chosen) < count:
        best = max(
            left,
            key=lambda each: min(
                sum(each[key] != other[key] for key in each) for other in (*held, *chosen)
            ),
        )
        chosen.append(best)
        left.remove(best)
    return chosen


def _matches(when: Settings, settings: Settings) -> bool:
    return all(settings[key] is value for key, value in when.items())


def _outer_switches(study: Study, points: Iterable[_Point]) -> frozenset[str]:
    # The switches that a sweep holds at one setting: those no warm start crosses, those that
    # change what is claimed of a state, and those that another one depends on.
    keys = set(study.keys)
    outer = {
        key
        for key in keys
        if any(key == entry or key.startswith(f"{entry}.") for entry in WARM_START_BARRIERS)
    }
    outer |= {key for claim in study.claims for key in claim.when}
    for point in points:
        for mark in point.marks.values():
            outer |= keys & set(mark.needs)
            if mark.kind == "factor":
                holders = [point.marks[each] for each in mark.within]
                own = [str(h.on) if h.path == TERMS_PATH else h.path for h in holders]
                if all(each in keys for each in own):
                    outer |= {str(each) for each in own}
    for key in keys:
        record = switch_at(key)
        if record is not None and (record.requires or record.excludes):
            outer.add(key)
    return frozenset(outer)


def compiled(study: Study, base: CaseDocument | None = None) -> Compiled:
    """Return a study's states and what each combination of its switches points at.

    Parameters
    ----------
    base
        The base case already read; None reads the file that the study names.

    Raises
    ------
    InvalidValueError
        A switch that no point's model has, more states at one point than the budget, a field that
        no state has, or a group of states to confirm or check that the axes do not hold.
    """
    beside = study.base_path().parent
    document = load_case(study.base_path()) if base is None else base
    points = [_Point(study, document, beside, index) for index in range(len(_points(study)))]
    absent = [key for key in study.keys if not any(point.of[key] for point in points)]
    if absent:
        raise InvalidValueError(
            f"The study {study.name} switches {listed(absent)}, which changes no part of its "
            "model's equations. Remove it from switches."
        )
    states: list[State] = []
    table: list[tuple[int, ...]] = []
    for point in points:
        found, numbers = _states_at(point, len(states))
        planned = sum(not state.refused for state in found)
        if planned > study.budget:
            raise InvalidValueError(
                f"The study {study.name} solves {planned} states at the point "
                f"{_worded(point.laid) or 'of its base case'}. Its budget is {study.budget}. "
                "Remove a switch, or state in claims what a group of states depends on."
            )
        states += found
        table.append(numbers)
    whole = Compiled(
        study=study,
        base=document,
        points=tuple(point.laid for point in points),
        equations=tuple(point.equations for point in points),
        states=tuple(states),
        combinations=tuple(table),
        _outer=_outer_switches(study, points),
    )
    # Read here, because the solves are over when an export or a confirmation asks for them.
    for groups in (study.confirm, study.mesh_check.of):
        whole.chosen(groups)
    _check_fields(whole)
    return whole


def _check_fields(found: Compiled) -> None:
    known: set[str] = set()
    # The state with the most switches on at each point: the flow brings its fields in.
    fullest: dict[int, State] = {}
    for state in sorted(found.states, key=lambda each: -sum(each.settings.values())):
        if not state.refused:
            fullest.setdefault(state.point, state)
    for state in fullest.values():
        document = substitute(found.base, state.assignments)
        model = case_model(resolve(document, base=found.study.base_path().parent))
        keys = field_keys(model)
        known |= {key for key, parts in keys.items() if parts == 1}
        known |= {name for name, (key, _) in FIELD_ALIASES.items() if key in keys}
    for entry in found.study.fields:
        group = MapField(field=entry) if isinstance(entry, str) else entry
        if group.field not in {"concentrations", "potential", "velocity", *known}:
            raise InvalidValueError(
                f"The study {found.study.name} maps the field {group.field}, which no state has. "
                f"Name concentrations, potential, velocity or one of {listed(sorted(known))}."
            )
        if group.scale == "log" and not group.field.startswith(("concentrations", "c_")):
            raise InvalidValueError(
                f"The study {found.study.name} maps {group.field} on a logarithmic scale. Only a "
                "concentration is above zero everywhere. Take linear or signed."
            )


def _states_at(point: _Point, first: int) -> tuple[list[State], tuple[int, ...]]:
    study = point.study
    states: list[State] = []
    index_of: dict[Hashable, int] = {}
    pools: dict[int, dict[Hashable, tuple[dict[str, bool], frozenset[str]]]] = {}
    held: dict[int, list[Settings]] = {}

    def add(settings: dict[str, bool], live: Collection[str], claim: int | None) -> int:
        key = tuple(settings.values())
        if key not in index_of:
            index_of[key] = len(states)
            states.append(_state(point, settings, live, claim))
            if claim is not None:
                held.setdefault(claim, []).append(settings)
        return index_of[key]

    numbers: list[int] = []
    for number in range(1 << len(study.keys)):
        off = study.closed([key for bit, key in enumerate(study.keys) if number >> bit & 1])
        settings, live = point.folded(off)
        claim = next(
            (at for at, each in enumerate(study.claims) if _matches(each.when, settings)), None
        )
        if claim is not None:
            pools.setdefault(claim, {}).setdefault(tuple(settings.values()), (settings, live))
            kept = {*study.claims[claim].when, *study.claims[claim].depends_on}
            settings = {
                key: value if key in kept else point.base_value(key)
                for key, value in settings.items()
            }
            live = frozenset(live & kept)
        numbers.append(first + add(settings, live, claim))
    for claim, pool in pools.items():
        rest = {key: each for key, each in pool.items() if key not in index_of}
        chosen = _spread(
            [each for each, _ in rest.values()], held[claim], study.claims[claim].sample
        )
        for sample in chosen:
            _, live = rest[tuple(sample.values())]
            states.append(replace(_state(point, dict(sample), live, claim), sample=True))
    return states, tuple(numbers)


def _state(
    point: _Point, settings: dict[str, bool], live: Collection[str], claim: int | None
) -> State:
    assignments = point.assignments(settings, live)
    return State(
        id=short(str(_key(assignments))),
        point=point.index,
        settings=settings,
        assignments=assignments,
        claim=claim,
        refused=point.refusal(assignments),
    )


def dumped(document: SweepDocument) -> str:
    """Return a sweep as the text of its file."""
    body = {
        "schema": document.schema_id,
        "name": document.name,
        "base": str(document.base),
        "workers": document.workers,
        "axes": [axis.written() for axis in document.axes],
    }
    return str(yaml.safe_dump(body, sort_keys=False))
