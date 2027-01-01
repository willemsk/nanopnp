"""The guided route: its eight steps from a structure to a conductance, read from the project."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal

from pydantic import BaseModel, ConfigDict

from nanopnp.api.project.studies import Preflight
from nanopnp.core.quantities import unit_of
from nanopnp.gui.web.blocked import (
    SETUP_TOOL,
    Blocked,
    blocked_by,
    study_blocked,
    to_field,
    to_study,
)
from nanopnp.gui.web.builds import REFUSED, BuiltModel
from nanopnp.gui.web.continuum import ContinuumModel
from nanopnp.gui.web.fields import label_of, plain
from nanopnp.gui.web.forms import Action
from nanopnp.gui.web.molecular import MolecularModel, pore_atoms
from nanopnp.gui.web.study import (
    StudyModel,
    listed,
    named_model,
    own_path,
    path_symbol,
    preflight,
    record_of,
)
from nanopnp.io.case_paths import value_at
from nanopnp.io.models import MODEL_KINDS
from nanopnp.mesh.sizing import SIZES, WALL_CEILING_NM, case_sizes, resolve_wall_size
from nanopnp.structure.orient import placement

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.gui.web.look import Look
    from nanopnp.gui.web.queue import Entry, Queue

__all__ = ["BIAS", "SALT", "STEPS", "RouteStep", "RouteTarget", "RouteView", "StepId", "route"]

SALT = "electrolyte.concentration_M"
"""The case path of the salt's concentration."""

BIAS = "boundary_conditions.bias_V"
"""The case path of the bias."""

StepId = Literal["structure", "charges", "mesh", "salt", "bias", "run", "queue", "conductance"]

STEPS: dict[StepId, str] = {
    "structure": "Load a structure",
    "charges": "Assign the charges",
    "mesh": "Build the mesh",
    "salt": "Set the salt",
    "bias": "Set the bias",
    "run": "Start the run",
    "queue": "Follow the run",
    "conductance": "Read the conductance",
}
"""The route's steps in their order, each with its title."""

BUILDING = "The build is running. Wait until it ends."
RUNNING = "The run has not ended yet."
NOT_STARTED = "No run has started. Press Run study first."
NO_STRUCTURE = "The pore comes from the continuum model, so the study uses no structure."
NO_BIAS = "The conductance cannot be calculated at 0 V. Set a bias other than 0."


class _Part(BaseModel):
    model_config = ConfigDict(frozen=True)


class RouteTarget(_Part):
    """Where the control of a step stands, for the page to show it and light it.

    Parameters
    ----------
    item, tool
        The item and the tool, ``<suite>:<id>``, whose form holds the control; empty for a control
        that stands in no form.
    field
        The case path of the field lit.
    action
        The id of the form's button lit.
    panel
        What is lit outside a form: ``first-study``, the panel that starts an empty project;
        ``new-study``, the button that makes a study; or a tab of the bottom panel, ``queue`` or
        ``analysis:quantities``.
    run
        The run that Analysis shows first, its folder relative to the project's.
    """

    item: str = ""
    tool: str = ""
    field: str | None = None
    action: str | None = None
    panel: str | None = None
    run: str | None = None


class RouteStep(_Part):
    """One step: what its card says, whether it is done, and why *Next* waits.

    Parameters
    ----------
    held
        Why the route does not go on from the step yet; None where it does.
    link
        The button that leads to what ``held`` names, where that is not the step's own control.
    """

    id: StepId
    title: str
    lines: list[str]
    target: RouteTarget
    done: bool
    held: str | None = None
    link: Action | None = None


class RouteView(_Part):
    """The route over one study: its steps in their order, and the first one not done, ``at``."""

    study: str | None
    at: StepId
    steps: list[RouteStep]


def route(
    project: Project, queue: Queue, study: str | None, look: Look, *, cleaned: int = 0
) -> RouteView:
    """Return the route's steps as the project, its store and its queue stand.

    Parameters
    ----------
    study
        The study the route follows; the project's first where it names none of the project's.
    cleaned
        How often the store was cleaned, as :func:`~nanopnp.gui.web.study.preflight` takes it.
    """
    studies = project.items("study")
    if not studies:
        return _unstarted(project)
    name = study if study in studies else studies[0]
    model = StudyModel(project, name, queue)
    with model.keyed_once():
        steps = _Steps(model, queue, look, cleaned).all()
    return RouteView(study=name, at=_first(steps), steps=steps)


# The first step not done. A salt that is refused comes before the mesh, which is sized for it.
def _first(steps: Sequence[RouteStep]) -> StepId:
    at = next((step.id for step in steps if not step.done), steps[-1].id)
    salt = next(step for step in steps if step.id == "salt")
    return "salt" if at == "mesh" and salt.held is not None else at


def _unstarted(project: Project) -> RouteView:
    empty = not any(project.items(kind) for kind in MODEL_KINDS)
    first = RouteStep(
        id="structure",
        title=STEPS["structure"],
        lines=[
            "Drop a structure file, choose one, fetch one by its PDB ID, or use the example pore.",
            "A calculation starts from the atomic structure of a pore. Your choice creates a study "
            "with its three models: molecular, continuum and physics.",
        ]
        if empty
        else [
            "Create a study that uses one model of each kind. The project has models but no study "
            "yet."
        ],
        target=RouteTarget(panel="first-study" if empty else "new-study"),
        done=False,
        held="The project has no study yet.",
        link=None if empty else to_study(project),
    )
    later = [
        RouteStep(
            id=each,
            title=title,
            lines=[],
            target=RouteTarget(),
            done=False,
            held="The project has no study yet.",
        )
        for each, title in STEPS.items()
        if each != "structure"
    ]
    return RouteView(study=None, at="structure", steps=[first, *later])


# Whether a structure file stands along z as stage 1 asks, by its path, its time and its chains.
_UPRIGHT: dict[tuple[Path, int, str], bool] = {}


def _upright(model: MolecularModel) -> bool:
    source = model.source()
    if source is None or not source.is_file():
        return False
    try:
        chains = model.named_chains().replace("+", ",")
        key = (source, source.stat().st_mtime_ns, chains)
        if key not in _UPRIGHT:
            _UPRIGHT[key] = placement(pore_atoms(source, chains), cis_end="wider").upright
    except REFUSED:
        # *Save prepared* says why the file is refused.
        return False
    return _UPRIGHT[key]


# Why a step is not done, and the button to what is wrong.
@dataclass(frozen=True)
class _Held:
    why: str | None = None
    link: Action | None = None


@dataclass
class _Steps:
    model: StudyModel
    queue: Queue
    look: Look
    cleaned: int

    def all(self) -> list[RouteStep]:
        ran, passes = self.ran, self.passes
        salt, bias = self.salt_held(), self.bias_held()
        bias_set = bias.why is None
        return [
            self.structure(passes),
            self.charges(passes),
            self.mesh(passes),
            # The preset's salt is a value like any other, so the bias after it says it was seen.
            self.step(
                "salt", self.salt_lines(), self.value_at(SALT, "physics:electrolyte"), salt,
                done=bias_set and (salt.why is None or ran),
            ),
            self.step(
                "bias",
                [
                    "The bias is the voltage across the pore, and it drives the ionic current. "
                    "Enter a value, such as 0.05 V. It applies to this study only.",
                ],
                self.value_at(BIAS, SETUP_TOOL),
                bias,
                done=bias_set,
            ),
            self.run(),
            self.followed(),
            self.conductance(),
        ]  # fmt: skip

    def step(
        self, id: StepId, lines: list[str], target: RouteTarget, held: _Held, *, done: bool
    ) -> RouteStep:
        return RouteStep(
            id=id,
            title=STEPS[id],
            lines=lines,
            target=target,
            done=done,
            held=held.why,
            link=held.link,
        )

    # -- what the project holds ----------------------------------------------------------------

    @cached_property
    def item(self) -> str:
        return f"study/{self.model.name}"

    @cached_property
    def molecular(self) -> MolecularModel | None:
        name = named_model(self.model, "molecular")
        return None if name is None else MolecularModel(self.model.project, name, self.queue)

    @cached_property
    def continuum(self) -> ContinuumModel | None:
        name = named_model(self.model, "continuum")
        return None if name is None else ContinuumModel(self.model.project, name, self.queue)

    # The kinds of the study's models that build, asked once a read and before the plan: a build
    # that ended between the two would read as neither running nor built.
    @cached_property
    def building(self) -> frozenset[str]:
        models = (self.molecular, self.continuum)
        return frozenset(each.kind for each in models if each is not None and each.building)

    # The queue as it stood at one moment, which every step reads: a run that ends while the steps
    # are worked out ends for all of them, at the next read. After the builds, whose end the count
    # of the ended entries has to hold.
    @cached_property
    def entries(self) -> tuple[Entry, ...]:
        _ = self.building
        return self.queue.snapshot()

    @cached_property
    def planned(self) -> Preflight | str:
        ended = sum(entry.ended for entry in self.entries)
        return preflight(self.model, ended, self.cleaned)

    @cached_property
    def blocked(self) -> Blocked | None:
        return study_blocked(self.model, self.look)

    # Looked for after the queue is read: a run done by then has written its record.
    @cached_property
    def standing(self) -> Path | None:
        _ = self.entries
        try:
            return self.model.project.runs.standing(self.model.name, read=record_of)
        except (*REFUSED, TypeError):
            return None

    # The study's last run that the queue still shows, where none that finished stands.
    @cached_property
    def entry(self) -> Entry | None:
        if self.standing is not None:
            return None
        mine = [e for e in self.entries if e.counted and e.study == self.model.name]
        last = mine[-1] if mine else None
        if last is None or last.cleared or last.status == "done":
            # A run done that does not stand was of the study as it was before a change.
            return None
        return last

    # Whether a run waits, runs, stands, or failed with its cause to correct.
    @property
    def ran(self) -> bool:
        return self.standing is not None or self.entry is not None

    # Whether a run stands, or waits or runs and so builds what is missing. One that failed or was
    # stopped may have ended before any stage: what it left is asked of the store.
    @property
    def passes(self) -> bool:
        return self.standing is not None or (self.entry is not None and not self.entry.ended)

    # -- the builds ----------------------------------------------------------------------------

    def built(self, stage: str, model: BuiltModel | None) -> bool:
        if isinstance(self.planned, Preflight):
            # A stage the study does not walk, as one whose result a file gives, waits for nothing.
            return stage not in self.planned.builds
        return model is not None and model.states().get(stage) == "built"

    # Whether the study reads what a stage gives; False only where its plan says so.
    def walks(self, stage: str) -> bool:
        plan = self.planned
        return isinstance(plan, str) or stage in plan.builds or stage in plan.reuses

    # Whether the molecular model names neither a structure nor a PQR file.
    @cached_property
    def bare(self) -> bool:
        model = self.molecular
        if model is None or model.problem() is not None:
            return False
        return not model.has_structure() and model.pqr() is None

    # Whether the study's pore comes from its continuum model, which then reads no structure.
    @cached_property
    def own_pore(self) -> bool:
        return self.continuum is not None and self.continuum.own_outline() is not None

    # Why a model's stage is not built, ``stages`` those whose refusal is the step's own.
    def unbuilt(self, model: BuiltModel | None, stages: Sequence[str] | None, words: str) -> _Held:
        if model is None:
            return _Held(words)
        if model.kind in self.building:
            return _Held(BUILDING)
        problem = model.problem()
        if problem is not None:
            return self.refused(model, problem.message, model.refused_path(problem))
        last = model.refusal()
        if last is not None and (stages is None or last[0] in stages):
            return self.refused(model, last[1].message, model.refused_path(last[1]))
        if isinstance(self.planned, str):
            found = self.blocked
            if found is None:
                return _Held(plain(self.planned, self.look))
            return _Held(found.reason, next(iter(to_field(found)), None))
        return _Held(words)

    def refused(self, model: BuiltModel, message: str, path: str | None) -> _Held:
        said = plain(message, self.look, () if path is None else (path,))
        if path is None:
            return _Held(said)
        return _Held(said, self.to_value(f"{model.kind}/{model.name}", path))

    def to_value(self, item: str, path: str) -> Action:
        args = {"item": item, "path": path}
        label = f"Go to {label_of(path)}"
        return Action(id="to-field", label=label, command="app:show-field", args=args)

    def tool(self, model: BuiltModel | None, tool: str, action: str) -> RouteTarget:
        if model is None:
            # The model is outside the project: Study setup is where another is named.
            return RouteTarget(item=self.item, tool=SETUP_TOOL)
        return RouteTarget(item=f"{model.kind}/{model.name}", tool=tool, action=action)

    # A step whose result the model's PQR file gives: its form has no button to press.
    def given(self, id: StepId, line: str, target: RouteTarget) -> RouteStep:
        return self.step(id, [line], target, _Held(), done=True)

    # The step of a structure that the molecular model does not name, or whose file is gone; None
    # where the file is there.
    def unnamed(self) -> RouteStep | None:
        model = self.molecular
        source = None if model is None else model.source()
        if model is None or not (self.bare or (source is not None and not source.is_file())):
            return None
        target = RouteTarget(
            item=f"molecular/{model.name}", tool="molecular:prepare", field="structure.source.path"
        )
        if self.bare and (self.own_pore or self.built("structure", model)):
            return self.given("structure", NO_STRUCTURE, target)
        why = "The molecular model has no structure file."
        if source is not None:
            why = f"The structure file {source.name} does not exist."
        lines = [
            "Choose a structure file in the highlighted field to add it to the molecular model.",
            "The study needs the atomic structure of a pore.",
        ]
        return self.step("structure", lines, target, _Held(why), done=False)

    def structure(self, passes: bool) -> RouteStep:
        model, stage = self.molecular, "structure"
        if model is not None and model.pqr() is not None:
            return self.given(
                "structure",
                "A PQR file already gives the position of each atom, so there is nothing to "
                "prepare.",
                RouteTarget(
                    item=f"molecular/{model.name}",
                    tool="molecular:prepare",
                    field="structure.source.path",
                ),
            )
        unnamed = self.unnamed()
        if unnamed is not None:
            return unnamed
        built = self.built(stage, model)
        if passes or built:
            lines = ["The structure is loaded and aligned with the z axis."]
            if not self.walks(stage):
                lines = [NO_STRUCTURE]
            elif not built and self.standing is None:
                lines = [
                    "The run loads the structure and finds its axis, so there is nothing to "
                    "build first."
                ]
            target = self.tool(model, "molecular:prepare", "build")
            return self.step("structure", lines, target, _Held(), done=True)
        refusal = None if model is None else model.refusal()
        refused = refusal is not None and refusal[0] == stage
        # A prepared file is not prepared again, whatever its build was refused for.
        tilted = model is not None and model.record() is None and (refused or not _upright(model))
        held = self.unbuilt(
            model,
            (stage,),
            "The structure is not prepared yet." if tilted else "The ensemble is not built yet.",
        )
        lines = [
            "Press Build to load the chains of the structure and find the symmetry axis that they "
            "share.",
            "The structure in this file is aligned with the z axis.",
        ]
        if tilted:
            lines = [
                "Press Save prepared to align the pore with the z axis in a copy. Your original "
                "file stays as it is.",
                "The equations are solved around the z axis, but the pore in this file is not "
                "aligned with it yet.",
            ]
        target = self.tool(model, "molecular:prepare", "save-prepared" if tilted else "build")
        return self.step("structure", lines, target, held, done=False)

    def charges(self, passes: bool) -> RouteStep:
        model = self.molecular
        if model is not None and model.pqr() is not None:
            return self.given(
                "charges",
                "The PQR file already gives the charge of each atom, so there is nothing to build.",
                RouteTarget(
                    item=f"molecular/{model.name}", tool="molecular:protonation", field="charge.ph"
                ),
            )
        if model is not None and self.bare and self.own_pore:
            return self.given(
                "charges",
                "The study uses no structure, so there are no charges to build.",
                RouteTarget(
                    item=f"molecular/{model.name}", tool="molecular:protonation", field="charge.ph"
                ),
            )
        done = passes or self.built("protonation", model)
        lines = [
            "The charge of a protein depends on the pH. Press Build molecular model to assign a "
            "charge to each residue at the pH shown.",
            "This takes a minute or two for a whole pore.",
        ]
        held = _Held()
        if not done:
            held = self.unbuilt(model, ("protonation",), "The charges are not built yet.")
        target = self.tool(model, "molecular:protonation", "build")
        return self.step("charges", lines, target, held, done=done)

    # What the mesh's sizes are against the reference model's, whose sizes are the defaults.
    def sizes_said(self, model: ContinuumModel | None) -> str:
        resolved = (self.model if model is None else model)._resolved()
        if resolved is None:
            return ""
        case = resolved.document
        scale = case.numerics.mesh.size_scale
        # A wall size that is typed, or sized at another concentration, can equal the default.
        wall = resolve_wall_size(case, permittivity_0=resolved.electrolyte.permittivity_0)
        changed = case_sizes(case) != SIZES or not math.isclose(
            wall.wall_h_nm, WALL_CEILING_NM * scale
        )
        if scale == 1.0 and not changed:
            return (
                "The element sizes are already set to those of the reference model, so you can "
                "start without changing them."
            )
        keep = "You can keep these sizes or change them before you build."
        if changed and scale == 1.0:
            return f"Some element sizes differ from those of the reference model. {keep}"
        if changed:
            return (
                f"The size scale is {scale:g}, and some element sizes differ from those of the "
                f"reference model. {keep}"
            )
        way = "larger" if scale > 1.0 else "smaller"
        return (
            f"The size scale is {scale:g}, so the elements are {way} than those of the reference "
            f"model. {keep}"
        )

    def mesh(self, passes: bool) -> RouteStep:
        model = self.continuum
        done = passes or self.built("mesh", model)
        lines = [
            "The equations are solved on a mesh: the pore, the membrane and the reservoirs, "
            "divided into small triangles.",
            f"Press Build mesh to create it. {self.sizes_said(model)}".rstrip(),
        ]
        held = _Held() if done else self.unbuilt(model, None, "The mesh is not built yet.")
        target = self.tool(model, "continuum:mesh", "build")
        return self.step("mesh", lines, target, held, done=done)

    # -- the values ----------------------------------------------------------------------------

    def value(self, path: str) -> float | None:
        case = self.model.case()
        try:
            found: Any = None if case is None else value_at(case, path)
        except KeyError:
            return None
        return float(found) if isinstance(found, int | float) else None

    # The field that sets a value: the study's where it sets it or its form lists it, else the
    # physics model's.
    def value_at(self, path: str, tool: str) -> RouteTarget:
        own = own_path(self.model, path)
        lists = tool == SETUP_TOOL and any(each.path == path for each in listed(self.model))
        name = named_model(self.model, "physics")
        if own is not None or lists or name is None:
            return RouteTarget(item=self.item, tool=SETUP_TOOL, field=own or path)
        held = "physics:conditions" if tool == SETUP_TOOL else tool
        return RouteTarget(item=f"physics/{name}", tool=held, field=path)

    # The concentrations the study may take: those its corrections were fitted over, within the
    # range its physics model gives the value where it gives one.
    @cached_property
    def salts(self) -> tuple[float, float | None]:
        resolved = self.model.resolved()
        low, high = (0.0, None) if resolved is None else resolved.electrolyte.validity_M
        for each in listed(self.model):
            if each.path == SALT:
                low = low if each.low is None else max(low, each.low)
                ends = [end for end in (high, each.high) if end is not None]
                high = min(ends) if ends else None
        return low, high

    def salt_range(self) -> str:
        symbol = path_symbol(SALT)
        unit = self.look.unit(symbol)[0]
        low, high = self.salts
        least = f"{self.look.converted(low, symbol):g}"
        if high is None:
            return f"c {'≥' if low > 0 else '>'} {least} {unit}"
        most = f"{self.look.converted(high, symbol):g}"
        return f"{least} {'≤' if low > 0 else '<'} c ≤ {most} {unit}"

    def salt_lines(self) -> list[str]:
        value = self.value(SALT)
        now = "" if value is None else self.look.text(value, path_symbol(SALT), exact=True)
        kept = (
            f"Keep the salt concentration of {now} or enter another value."
            if now
            else "Enter the salt concentration."
        )
        return [f"{kept} The corrections are valid for {self.salt_range()}."]

    def salt_held(self) -> _Held:
        value = self.value(SALT)
        low, high = self.salts
        if value is None:
            found = self.blocked
            why = "The salt concentration is not set." if found is None else found.reason
            return _Held(f"{why} Set {self.salt_range()}.")
        if value > 0 and value >= low and (high is None or value <= high):
            return _Held()
        said = self.look.text(value, path_symbol(SALT), exact=True)
        return _Held(f"{said} is outside the range of the corrections. Set {self.salt_range()}.")

    def bias_held(self) -> _Held:
        value = self.value(BIAS)
        if value is None:
            return _Held("The bias is not set. Set a bias other than 0.")
        return _Held(NO_BIAS) if value == 0 else _Held()

    # -- the run -------------------------------------------------------------------------------

    def run(self) -> RouteStep:
        blocked = self.blocked
        if self.ran:
            held = _Held()
        elif blocked is not None:
            held = _Held(blocked.reason, next(iter(to_field(blocked)), None))
        elif isinstance(self.planned, str):
            held = _Held(plain(self.planned, self.look))
        else:
            held = _Held(NOT_STARTED)
        lines = [
            "Press Run study to solve the equations. For a whole pore with the published mesh, "
            "this can take tens of minutes.",
            "The run continues if you close this page.",
        ]
        target = RouteTarget(item=self.item, tool="study:runs", action="run")
        return self.step("run", lines, target, held, done=self.ran)

    def followed(self) -> RouteStep:
        entry, link = self.entry, None
        if self.standing is not None:
            why = None
        elif entry is None:
            why = NOT_STARTED
        elif not entry.ended:
            why = RUNNING
        else:
            why, link = self.failure(entry)
        lines = [
            "The queue shows the progress of the run.",
            "You can continue working in the project in the meantime.",
        ]
        if entry is not None and entry.ended:
            lines = [
                "The run ended without a result.",
                "Press Retry in the queue when the study can run again.",
            ]
        held = _Held(why, link)
        target = RouteTarget(panel="queue")
        return self.step("queue", lines, target, held, done=self.standing is not None)

    def failure(self, entry: Entry) -> tuple[str, Action | None]:
        if entry.word == "stopped":
            return "The run was stopped before it ended.", None
        refusal = None if entry.run is None else entry.run.refusal
        if refusal is None:
            return "The run failed. See the log for the reason.", None
        cause = blocked_by(self.model, refusal, self.look)
        return f"The run failed. {cause.reason}", next(iter(to_field(cause)), None)

    def conductance(self) -> RouteStep:
        run = self.standing
        if run is None:
            held = _Held(RUNNING if self.ran else NOT_STARTED)
            target = RouteTarget(panel="analysis:quantities")
            return self.step("conductance", [], target, held, done=False)
        record = record_of(run)
        quantities: Mapping[str, Any] = {} if record is None else record.quantities
        lines = ["Quantities lists the current and the conductance of the run."]
        said = [self.recorded(quantities, name) for name in ("conductance_S", "bias_V")]
        if all(said):
            lines.insert(0, f"The conductance is {said[0]} at {said[1]}.")
        else:
            lines.insert(0, "No conductance was recorded for this run.")
        folder = run.relative_to(self.model.project.root).as_posix()
        target = RouteTarget(panel="analysis:quantities", run=folder)
        return self.step("conductance", lines, target, _Held(), done=False)

    def recorded(self, quantities: Mapping[str, Any], name: str) -> str:
        value = quantities.get(name)
        if not isinstance(value, int | float):
            return ""
        symbol, factor = self.look.display(unit_of(name))
        return self.look.text(float(value) * factor, symbol)
