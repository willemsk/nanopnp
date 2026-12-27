"""A model built alone in the workbench: what the store holds of it, and the walk that builds it."""

from __future__ import annotations

import shutil
import tempfile
import time
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, Protocol, TypeVar, cast

from nanopnp.api.project import Problem, Project
from nanopnp.core.errors import (
    EXIT_UNEXPECTED,
    InvalidValueError,
    NanopnpError,
    Refusal,
    refusal_of,
)
from nanopnp.core.paths import without_root
from nanopnp.core.quantities import UNITS, Unit, unit_of
from nanopnp.core.stages import describe, walk_order
from nanopnp.gui.solver import Cancelled, Failed, Finished, RunRequest, SolverProcess, Stage
from nanopnp.gui.web.misread import Misread, misread_at, written_body
from nanopnp.gui.web.queue import LOCK, Entry, Queue, cause_of
from nanopnp.gui.web.screens import Tool
from nanopnp.io.models import owner_of, read_model_file
from nanopnp.io.project import ITEM_SUITES, STORE_FOLDER, SUITES, ItemKind, Suite
from nanopnp.pipeline.case import resolve
from nanopnp.pipeline.run import keyed_walk, selected_stages

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Callable

    from nanopnp.api.case import Case
    from nanopnp.io.artefact import Artefact
    from nanopnp.io.models import ModelKind
    from nanopnp.io.resolved import ResolvedCase

__all__ = [
    "BUILDS",
    "RECORDED",
    "RECORD_TIME",
    "STAGE_TITLES",
    "STATES",
    "BuiltModel",
    "RecordRow",
    "StageState",
    "ToolModel",
    "cancel_builds",
    "covering",
    "dismiss_held",
    "move_held",
    "record_leaves",
    "refusals",
    "relative",
    "tool_states",
]

StageState = Literal["empty", "building", "built", "refused"]
RowState = Literal["none", "empty", "building", "built", "stale", "blocked"]

BUILDS: dict[str, tuple[str | None, str, str]] = {
    "prepare": ("structure", "Build ensemble", "chain"),
    "ensemble": ("structure", "Build ensemble", "chain"),
    "protonation": ("protonation", "Build molecular model", "charge"),
    "edit": ("protonation", "Build molecular model", "changed"),
    "view": (None, "", "charge"),
    "density": ("symmetry", "Build density", ""),
    "outline": ("contour", "Build outline", ""),
    "region": ("region", "Build region", ""),
    "mesh": ("mesh", "Build mesh", ""),
    "equations": (None, "", ""),
    "electrolyte": (None, "", ""),
    "conditions": (None, "", ""),
    "names": (None, "", ""),
    "exposed": (None, "", ""),
    "overview": (None, "", ""),
    "setup": (None, "", ""),
    "sweep": (None, "", ""),
    "charge": ("charge", "Build charge map", ""),
    "runs": (None, "", ""),
}
"""The stage each tool's build walks to, the build's name and the colouring its view opens with;
a tool with no stage builds nothing."""

RECORDED: dict[str, tuple[str, ...]] = {"density": ("density", "symmetry")}
"""The stages a tool's build stores where they are more than its stage of `BUILDS`, in order."""

RECORD_TIME = "%Y-%m-%d %H:%M:%S UTC"
"""How a stage's record writes when the stage was built."""

PAYLOAD_DIGEST = "payload_digest"
"""The key of a stage's summary that hashes its payload: it stands for no figure."""

RecordRow = tuple[str, object, Unit | None]
"""One row of a stage's record: its name in words, its raw value, and its unit."""

# Kept out of `UNITS`, whose suffixes the names of a definition leave out: a saved expression that
# reads a run's `tilt_deg` would no longer find it.
_STAGE_UNITS = (Unit("_nm2", "nm²", "nanometer ** 2", None), Unit("_deg", "°", "degree", None))

_ANGSTROM_NM = 0.1
"""One ångström in nanometres, exact."""

STAGE_TITLES = {
    "structure": "Ensemble",
    "protonation": "Protonation",
    "density": "Density",
    "symmetry": "Reduction to (r, z)",
    "contour": "Outline",
    "region": "Region",
    "mesh": "Mesh",
    "charge": "Charge map",
}
"""Each stage a tool builds, as a build's progress and a refusal's title name it."""

STATES = {
    "empty": ("○", "not built", "state-none"),
    "building": ("●", "building", "state-run"),
    "built": ("✓", "built", "state-ok"),
    "refused": ("✕", "blocked", "state-err"),
}
"""Each stage state's glyph and word, the glyph never alone, and its colour class."""

NO_CASE = "blocked"
"""A tool's word where its model's file forms no case: it blocks every stage the suite builds."""

MODEL_BLOCKED = "The model is blocked"
"""What a form or a view says of a model whose file forms no case: its own note says why."""

_ROW_STATES: dict[StageState, RowState] = {
    "empty": "empty",
    "building": "building",
    "built": "built",
    "refused": "blocked",
}

_T = TypeVar("_T")

REFUSED = (NanopnpError, ValueError, KeyError, OSError)
"""What a model's file or its case raises where it forms no case to build."""


@dataclass
class _Build:
    process: SolverProcess
    entry: Entry
    folder: Path
    upto: str
    stage: str
    order: tuple[str, ...] = ()
    """The stages the walk selects, in its order, which a build's progress counts."""
    began: float | None = None
    """When its process started, in seconds since the epoch; None while it waits."""
    reported: bool = False
    """Whether the walk has named a stage: until it does, its place is the first of ``order``."""


@dataclass
class _Held:
    build: _Build | None = None
    refusal: tuple[str, Refusal] | None = None
    """The stage the last build was refused at, and what it said."""
    ended: int = 0
    """How many builds have ended: each may have stored what an earlier read did not find."""


# Each model's build and refusal outlive a window: keyed by project, slot and name.
_MODELS: dict[tuple[Path, str, str], _Held] = {}
_KINDS: dict[str, type[BuiltModel]] = {}


def _named(key: str) -> tuple[str, Unit | None, float]:
    # A key in words, the unit its suffix names, and the factor of its values to that unit; a key
    # that is no identifier, as a warning's own sentence, stays as it is.
    if not key.isidentifier():
        return key, None, 1.0
    if key.endswith("_A"):
        # The stages before the solve hold no current: their `_A` is ångström, as a force field
        # and a structure file give a length, and the workbench shows every length in metres.
        return key.removesuffix("_A").replace("_", " "), UNITS["_nm"], _ANGSTROM_NM
    unit = next((one for one in _STAGE_UNITS if key.endswith(one.suffix)), None) or unit_of(key)
    words = key if unit is None else key.removesuffix(unit.suffix)
    return words.replace("_", " "), unit, 1.0


def _scaled(value: object, factor: float) -> object:
    if factor == 1.0 or isinstance(value, bool):
        return value
    if isinstance(value, list | tuple):
        return [_scaled(each, factor) for each in value]
    return value * factor if isinstance(value, int | float) else value


def record_leaves(
    value: object, name: str = "", unit: Unit | None = None, factor: float = 1.0
) -> Iterator[RecordRow]:
    """Yield each figure of a stage's summary, in its order, named from its keys in words.

    A nested key is joined by a comma, and an entry of a list of mappings by its place, counted
    from 1. The unit is that of the nearest key whose suffix names one, which its words leave
    out: each material under ``material_charge_e`` is in e. A list of plain values is one figure,
    and so is an empty mapping.
    """
    if isinstance(value, Mapping) and value:
        for key, entry in value.items():
            if key == PAYLOAD_DIGEST:
                continue
            words, own, scale = _named(str(key))
            yield from record_leaves(
                entry,
                f"{name}, {words}" if name else words,
                unit if own is None else own,
                factor if own is None else scale,
            )
    elif isinstance(value, list | tuple) and value and all(isinstance(e, Mapping) for e in value):
        for place, entry in enumerate(value, start=1):
            yield from record_leaves(entry, f"{name}, {place}", unit, factor)
    else:
        yield name, _scaled(value, factor), unit


class ToolModel(Protocol):
    """What a suite's tools ask of the model they build: its stages' states and its build."""

    kind: ItemKind
    name: str
    project: Project

    def states(self) -> dict[str, StageState]:
        """Return each of the model's stages the walk runs, and its state."""

    def build(self, upto: str) -> None:
        """Start the walk that builds the model up to a stage, unless one is running."""

    def cancel(self) -> None:
        """Ask a running build to stop at its next check."""

    def refusal(self) -> tuple[str, Refusal] | None:
        """Return the stage the last build was refused at and its refusal, or None."""

    def problem(self) -> Refusal | None:
        """Return why the model's file forms no case, or None where it does."""

    def running_stage(self) -> str | None:
        """Return the stage a running build is at, or None where none runs."""

    def dismiss(self) -> None:
        """Forget the last build's refusal, as a value's change does."""

    def refused_path(self, refusal: Refusal) -> str | None:
        """Return the case path a refusal is about that the model holds, or None."""

    def unbuilt(self, tool: str) -> str | None:
        """Return why a tool's stage does not run for this model, its state's word, or None."""


def covering(tools: Sequence[Tool], running: str | None) -> str | None:
    """Return the stage of a suite's tools a running stage builds toward, or None.

    A walk runs the stages before a tool's own, such as a continuum model's molecular stages,
    under the first tool whose stage comes at or after the one running.
    """
    if running is None:
        return None
    order = walk_order()
    if running not in order:
        return None
    built = [BUILDS[tool.id][0] for tool in tools]
    later = [s for s in built if s is not None and order.index(s) >= order.index(running)]
    return min(later, key=order.index) if later else None


def tool_states(
    model: BuiltModel,
    tools: Sequence[Tool],
    states: Mapping[str, StageState] | None = None,
) -> dict[str, tuple[RowState, str]]:
    """Return each tool's row state and its word, by tool id, as the project tree draws them.

    A tool that builds nothing is ``none``; one whose stage the model does not walk is ``none``
    with the reason as its word; a file that forms no case blocks every tool that builds.
    ``states`` are the model's stage states where the caller has read them.
    """
    problem = model.problem()
    if states is None:
        states = model.states() if problem is None else {}
    found: dict[str, tuple[RowState, str]] = {}
    for tool in tools:
        stage = BUILDS.get(tool.id, (None, "", ""))[0]
        if stage is None:
            found[tool.id] = ("none", "")
        elif (reason := model.unbuilt(tool.id)) is not None:
            found[tool.id] = ("none", reason)
        elif problem is not None:
            found[tool.id] = ("blocked", NO_CASE)
        elif (state := states.get(stage)) is None:
            found[tool.id] = ("none", "")
        else:
            found[tool.id] = (_ROW_STATES[state], STATES[state][1])
    return found


def relative(refusal: Refusal, root: Path) -> Refusal:
    """Return a refusal with a project's root left out of its words and its file."""
    file = None if refusal.file is None else without_root(refusal.file, root)
    return replace(refusal, message=without_root(refusal.message, root), file=file)


def refusals(project: Project) -> tuple[Problem, ...]:
    """Return the last build's refusal of each model of a project, as its problems."""
    found = []
    with LOCK:
        # A copy: a write in another thread may hold a new model while this reads.
        every = list(_MODELS.items())
    for (root, slot, name), held in every:
        if root != project.root or held.refusal is None:
            continue
        model = _KINDS[slot](project, name)
        path = model.refused_path(held.refusal[1])
        found.append(Problem(f"{model.kind}/{name}", path, str(held.refusal[1]), model.suite()))
    return tuple(found)


def cancel_builds() -> None:
    """Cancel every build a window started, as the server does when it stops."""
    with LOCK:
        every = list(_MODELS.values())
    for held in every:
        if held.build is not None and held.build.process.running:
            held.build.process.cancel()


def move_held(root: Path, kind: ItemKind, name: str, new: str | None) -> None:
    """Hold a model's builds and refusals under its new name, or with None forget them."""
    with LOCK:
        # A copy, as in :func:`forget_held`.
        for key in [key for key in list(_MODELS) if key[0] == root and key[2] == name]:
            if _KINDS[key[1]].kind != kind:
                continue
            held = _MODELS.pop(key)
            if new is not None:
                _MODELS[(root, key[1], new)] = held


def forget_held(root: Path) -> None:
    """Forget every build and refusal of a project's models; the queue has stopped the builds."""
    with LOCK:
        # A copy, as below: a read in another thread may hold a new model meanwhile.
        for key in [key for key in list(_MODELS) if key[0] == root]:
            build = _MODELS.pop(key).build
            if build is not None:
                shutil.rmtree(build.folder, ignore_errors=True)


def dismiss_held(root: Path, kind: ItemKind, name: str) -> None:
    """Forget the last build's refusal of a model, as a value's change does, in every slot."""
    with LOCK:
        for key, held in list(_MODELS.items()):
            if key[0] == root and key[2] == name and _KINDS[key[1]].kind == kind:
                held.refusal = None


@dataclass
class BuiltModel:
    """A model its suite builds alone: each stage's state, its build and what it built.

    Parameters
    ----------
    queue
        The window's queue, which a build is entered in.
    """

    project: Project
    name: str
    queue: Queue = field(default_factory=Queue)
    _keyed: dict[str, object] | None = field(default=None, init=False, repr=False, compare=False)

    kind: ClassVar[ItemKind]
    slot: ClassVar[str]
    """What the model's build and refusal are held under: its kind, unless a suite of its own
    builds it further, as Meso builds a continuum model's charge."""
    stages: ClassVar[tuple[str, ...]]
    """The model's own stages, in the order the walk runs them."""
    upto: ClassVar[str] = ""
    """The stage the model's build walks to, the last of its own."""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "kind" in cls.__dict__ and "slot" not in cls.__dict__:
            cls.slot = cls.kind
        if "kind" in cls.__dict__ or "slot" in cls.__dict__:
            _KINDS[cls.slot] = cls

    @property
    def _held(self) -> _Held:
        return _MODELS.setdefault((self.project.root, self.slot, self.name), _Held())

    def suite(self) -> Suite:
        """Return the suite whose tools build the model: its slot's, else its kind's."""
        return next((suite for suite in SUITES if suite == self.slot), ITEM_SUITES[self.kind])

    @contextmanager
    def keyed_once(self) -> Iterator[None]:
        """Read the model's case and key its walk once for what runs inside, as a refresh does.

        Inside, the model's file is not written; a build's word read meanwhile drops the reads.
        """
        if self._keyed is not None:
            yield
            return
        self._keyed = {}
        try:
            yield
        finally:
            self._keyed = None

    def _once(self, what: str, read: Callable[[], _T]) -> _T:
        if self._keyed is None:
            return read()
        if what not in self._keyed:
            self._keyed[what] = read()
        return cast("_T", self._keyed[what])

    def body(self) -> dict[str, Any]:
        """Return the model file's own values, or none where it does not load."""
        found = self._read_body()
        return {} if found is None else found

    def written(self) -> dict[str, Any]:
        """Return the model file's own values, where it does not load as the file writes them."""
        found = self._read_body()
        return written_body(self._location()) if found is None else found

    def misread(self) -> Misread | None:
        """Return the value of the file that is not what its field takes, where it refuses it."""
        return self._once("misread", self._misread)

    def _misread(self) -> Misread | None:
        if self.kind == "study":
            # A study's value may be an expression, which its form shows as its text.
            return None
        location = self._location()
        try:
            read_model_file(cast("ModelKind", self.kind), location, rebase=False)
        except REFUSED as error:
            paths = getattr(error, "case_paths", ())
        else:
            problem = self.problem()
            paths = () if problem is None else problem.case_paths
        return misread_at(location, self.project.root, paths)

    def _location(self) -> Path:
        return self.project.path(cast("ModelKind", self.kind), self.name)

    def loads(self) -> bool:
        """Return whether the model's file loads, though it may hold no value of its own."""
        return self._read_body() is not None

    def _read_body(self) -> dict[str, Any] | None:
        kind = cast("ModelKind", self.kind)
        try:
            location = self.project.path(kind, self.name)
            return dict(read_model_file(kind, location, rebase=False).body)
        except REFUSED:
            return None

    def _built_case(self) -> Case | Refusal:
        try:
            return self.project.models.build_case(cast("ModelKind", self.kind), self.name)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)

    def case(self) -> Case | None:
        """Return the case that builds the model alone, or None where its file forms none."""
        found = self._once("case", self._built_case)
        return None if isinstance(found, Refusal) else found

    def problem(self) -> Refusal | None:
        """Return why the model's file forms no case, or None where it does."""
        found = self._once("case", self._built_case)
        return found if isinstance(found, Refusal) else None

    def owns(self, path: str) -> bool:
        """Return whether a case path is one of the model's own values."""
        return owner_of(path) == self.kind

    def refused_path(self, refusal: Refusal) -> str | None:
        """Return the first case path a refusal is about that the model holds, or None."""
        return next((path for path in refusal.case_paths if self.owns(path)), None)

    def _resolved(self) -> ResolvedCase | None:
        def read() -> ResolvedCase | None:
            case = self.case()
            if case is None:
                return None
            try:
                return resolve(case, base=case.source.base)
            except REFUSED:
                return None

        return self._once("resolved", read)

    def _selected(self, upto: str) -> tuple[str, ...] | None:
        resolved = self._resolved()
        if resolved is None:
            return None
        try:
            return self._once(f"selected:{upto}", lambda: selected_stages(resolved, upto))
        except REFUSED:
            return None

    def walked(self) -> tuple[str, ...]:
        """Return the model's own stages its build walks: a supplied input drops some."""
        return self._once("walked", self._walked)

    def _walked(self) -> tuple[str, ...]:
        wanted = self._selected(self.upto)
        if wanted is None:
            return self.stages
        return tuple(stage for stage in self.stages if stage in wanted)

    def artefacts(self) -> dict[str, Artefact]:
        """Return the model's own stages the store holds for the model as it is now."""
        return dict(self._once(f"artefacts:{self._held.ended}", self._artefacts))

    def _artefacts(self) -> dict[str, Artefact]:
        resolved = self._resolved()
        wanted = self._selected(self.upto)
        if resolved is None or wanted is None:
            return {}
        store = self.project.session().store
        try:
            # Keyed to the model's last stage alone: a later stage's key reads the whole mesh,
            # which a view's every read would pay for.
            identities = keyed_walk(resolved, store=store, planned=set(), upto=self.upto or None)
        except REFUSED:
            return {}
        found: dict[str, Artefact] = {}
        for stage in self.stages:
            if stage not in wanted or stage not in identities or identities[stage].built:
                continue
            stored = store.get(describe(stage).artefact_schema, identities[stage].hash)
            if stored is not None:
                found[stage] = stored
        return found

    def stage_records(self, tool: str) -> list[tuple[str, list[RecordRow]]]:
        """Return each stage a tool's build stored, and what the stage recorded, in its order.

        The rows open with when the stage was built and the hash it is stored under. A stage the
        store does not hold for the model as it is now is left out.
        """
        stage = BUILDS.get(tool, (None, "", ""))[0]
        stored = self.artefacts() if stage is not None else {}
        found = []
        for each in RECORDED.get(tool, () if stage is None else (stage,)):
            if (artefact := stored.get(each)) is None:
                continue
            at = artefact.created_at
            when = None if at is None else datetime.fromisoformat(at).astimezone(UTC)
            head: list[RecordRow] = [
                ("Built", None if when is None else when.strftime(RECORD_TIME), None),
                ("Stored as", artefact.short_hash, None),
            ]
            found.append((each, [*head, *record_leaves(artefact.summary)]))
        return found

    def tip(self, tool: str, word: str) -> str | None:
        """Return what a tool's row says of its stage once built, its hash after ``word``."""
        stage = BUILDS.get(tool, (None, "", ""))[0]
        artefact = None if stage is None else self.artefacts().get(stage)
        return None if artefact is None else f"{word}, {artefact.short_hash}"

    def poll(self) -> None:
        """Read what a running build has said: its stage, its end, and a refusal."""
        with LOCK:
            self._poll()

    def _poll(self) -> None:
        held = self._held
        build = held.build
        if build is None or build.entry.status == "waiting":
            # A build waiting for a slot has no process yet: it has not ended.
            return
        if build.entry.cause == "dropped" and build.began is None:
            # Dropped from the queue's list before it started: cancelled, not refused.
            held.build = None
            shutil.rmtree(build.folder, ignore_errors=True)
            return
        # Read before the drain: a child that ended by then has posted its last word, which the
        # drain reads, where one ending after the drain would be taken for one that said nothing.
        # The queue marks the entry running before it spawns the child, maybe on another thread:
        # a child not yet alive has not ended, unless its start failed and ended the entry.
        ended = build.process.ended or build.entry.ended
        for event in build.process.drain():
            if self._keyed is not None:
                # A stage ended or the walk did: the store moved under the reads held.
                self._keyed.clear()
            if isinstance(event, Stage):
                build.stage = event.name
                build.reported = True
            elif isinstance(event, Finished):
                self.queue.set(build.entry, "done")
                held.build = None
            elif isinstance(event, Failed):
                held.refusal = (build.stage, relative(event.refusal, self.project.root))
                self.queue.set(build.entry, "failed", cause_of(event.exit_code))
                held.build = None
            elif isinstance(event, Cancelled):
                self.queue.set(build.entry, "failed", "dropped")
                held.build = None
        if held.build is None or ended:
            if held.build is not None:
                # The child ended without a last word, as a killed one does.
                held.refusal = (
                    build.stage,
                    Refusal(
                        "Stopped",
                        "The build stopped before it finished.",
                        (),
                        None,
                        EXIT_UNEXPECTED,
                    ),
                )
                self.queue.set(build.entry, "failed")
                held.build = None
            held.ended += 1
            shutil.rmtree(build.folder, ignore_errors=True)

    @property
    def building(self) -> bool:
        """Whether a build of the model is running."""
        self.poll()
        return self._held.build is not None

    def running_stage(self) -> str | None:
        """Return the stage a running build is at, or None where none runs."""
        self.poll()
        build = self._held.build
        return None if build is None else build.stage

    def progress(self) -> tuple[int, int, str, float | None] | None:
        """Return a running build's place: stage k of n, the stage's title and its start.

        The start is in seconds since the epoch, None while the build waits for a slot; the
        whole is None where no build runs.
        """
        self.poll()
        build = self._held.build
        if build is None:
            return None
        order = build.order or (build.stage,)
        # Until the walk names a stage it is at the first it selects, a molecular one among them.
        stage = build.stage if build.reported else order[0]
        k = order.index(stage) + 1 if stage in order else 1
        return k, len(order), STAGE_TITLES.get(stage, stage), build.began

    def unbuilt(self, tool: str) -> str | None:
        """Return why a tool's stage does not run for this model, its state's word, or None."""
        return None

    def build_held(self) -> str | None:
        """Return why the model's build waits, such as an edit not yet saved, or None."""
        return None

    def dismiss(self) -> None:
        """Forget the last build's refusal, as a value's change does."""
        self._held.refusal = None

    def refusal(self) -> tuple[str, Refusal] | None:
        """Return the stage the last build was refused at and its refusal, or None."""
        self.poll()
        return self._held.refusal

    def states(self) -> dict[str, StageState]:
        """Return each stage the build walks: built from the store, else building, refused or empty.

        A stage after a refused one is empty: it was not reached.
        """
        with LOCK:
            self._poll()
            held = replace(self._held)
        # After the build is read: one that ended by then has stored its stages, and one that ends
        # now is said to run, where the other order reads as neither running nor built.
        stored = self.artefacts()
        walked = self.walked()
        found: dict[str, StageState] = {}
        for index, stage in enumerate(self.stages):
            if stage not in walked:
                continue
            if stage in stored:
                found[stage] = "built"
            elif held.build is not None and index <= self.stages.index(held.build.upto):
                found[stage] = "building"
            elif held.refusal is not None and stage == held.refusal[0]:
                found[stage] = "refused"
            else:
                found[stage] = "empty"
        return found

    def build(self, upto: str) -> None:
        """Queue the walk that builds the model up to a stage, unless one is held.

        The walk starts when the queue has a slot, runs in a child process, writes no run
        directory, and reads the case from a temporary folder that is removed when it ends.
        """
        held = self._held
        self.poll()
        if held.build is not None:
            return
        case = self.case()
        if case is None:
            problem = self.problem()
            if problem is None:
                raise InvalidValueError(f"The {self.kind} model {self.name} is blocked.")
            raise InvalidValueError(
                problem.message,
                case_paths=problem.case_paths,
                file=problem.file,
                rule=problem.rule,
            )
        folder = Path(tempfile.mkdtemp(prefix="nanopnp-build-"))
        written = folder / f"{self.name}.case.yaml"
        written.write_text(case.dumps(), encoding="utf-8")
        process = SolverProcess(self.request(written, upto))
        selected = self._selected(upto) or ()
        order = tuple(stage for stage in walk_order() if stage in selected)

        started: list[float] = []

        def start() -> None:
            process.start()
            # The pump may start the entry before the build below is held, on the server's loop.
            started.append(time.time())
            if held.build is not None and held.build.process is process:
                held.build.began = started[0]

        entry = self.queue.add(
            f"{self.name} to {upto}",
            suite=self.suite(),
            start=start,
            poll=self.poll,
            cancel=process.cancel,
        )
        entry.item = f"{self.kind}/{self.name}"

        def again() -> None:
            # A fresh model reads the files again, as they are when the work is queued again.
            replace(self).build(upto)

        entry.again = again
        held.refusal = None
        # Until the walk names its first stage, the build is at the first of the model's own that
        # it walks: a supplied outline or an idealised pore runs no density.
        walked = self.walked()
        held.build = _Build(
            process, entry, folder, upto, walked[0] if walked else self.stages[0], order
        )
        if started:
            held.build.began = started[0]
        self.queue.pump()

    def request(self, case: Path, upto: str) -> RunRequest:
        """Return what the build's child is asked to walk: the case file, to a stage, unrecorded."""
        return RunRequest(
            case=str(case), store=str(self.project.root / STORE_FOLDER), upto=upto, write=False
        )

    def cancel(self) -> None:
        """Ask a running build to stop at its next check; a waiting one is dropped."""
        held = self._held
        build = held.build
        if build is None:
            return
        if build.entry.status == "waiting":
            self.queue.drop(build.entry)
            held.build = None
            shutil.rmtree(build.folder, ignore_errors=True)
            return
        build.process.cancel()
