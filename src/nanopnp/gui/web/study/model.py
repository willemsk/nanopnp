"""A study's model over its run records, and the words and forms its tools share."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal

import yaml

from nanopnp.api.solver import RunRequest
from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import MissingFileError, Refusal, refusal_of
from nanopnp.core.stages import walk_order
from nanopnp.gui.web.builds import REFUSED, STAGE_TITLES, BuiltModel, relative
from nanopnp.io.models import MODEL_KINDS
from nanopnp.io.project import RUNS_FOLDER, STORE_FOLDER, ItemKind
from nanopnp.io.runs import RunRecordError, read_record, record_stamp
from nanopnp.io.stamps import KEPT_RUNS, Pauses, Stamped
from nanopnp.pipeline.case import resolve
from nanopnp.sweep.generate import Sample

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.case import Case
    from nanopnp.io.resolved import ResolvedCase
    from nanopnp.io.runs import RunRecord


_ORDER = walk_order()
STAGES: tuple[str, ...] = _ORDER[_ORDER.index("structure") : _ORDER.index("charge") + 1]
"""The stages a study's build walks, stages 1 to 7, in the order the walk runs them."""

_RECORDS: Stamped[RunRecord] = Stamped(record_stamp, most=KEPT_RUNS)

_UNREAD = Pauses()


def record_of(directory: Path) -> RunRecord | None:
    """Return the run record of ``directory``, read once a change; None where it does not read.

    One that did not read is read again after a pause, since the cause may pass.
    """
    stamp = record_stamp(directory)
    if _UNREAD.waits(directory, stamp):
        return None
    try:
        record = _RECORDS(directory, read_record)
    except (MissingFileError, RunRecordError):
        if stamp is not None:
            _UNREAD.failed(directory, stamp)
        return None
    _UNREAD.forget(directory)
    return record


def reached(directory: Path) -> tuple[str, ...]:
    """Return the stages a run record lists, in walk order."""
    record = record_of(directory)
    return () if record is None else tuple(stage.name for stage in record.stages)


def charge_record(directory: Path) -> str | None:
    """Return the hash of the charge a run record names, or None where it reached no charge."""
    record = record_of(directory)
    charge = None if record is None else record.artefacts.get("charge")
    return charge.hash if charge is not None and charge.hash else None


@dataclass
class StudyModel(BuiltModel):
    """One study of a project: its stages 1 to 7, its build to the charge and its run records.

    The build writes its run record into ``runs/<study>/``.
    """

    kind: ClassVar[ItemKind] = "study"
    stages: ClassVar[tuple[str, ...]] = STAGES
    upto: ClassVar[str] = "charge"

    def owns(self, path: str) -> bool:
        """Return True: a study holds or pairs every value of its case."""
        return True

    def body(self) -> dict[str, Any]:
        """Return the study file's own values, or none where it does not load."""
        try:
            raw = load_yaml(self.project.path("study", self.name).read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError):
            return {}
        return raw if isinstance(raw, dict) else {}

    def _built_case(self) -> Case | Refusal:
        try:
            return self.project.studies.case(self.name)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)

    def run_refusal(self) -> Refusal | None:
        """Return why the study's case does not form, or cannot be run, or None where it can."""
        return self._once("run refusal", self._run_refusal)

    def _run_refusal(self) -> Refusal | None:
        problem = self.problem()
        case = self.case()
        if problem is not None or case is None or self._resolved() is not None:
            return problem
        try:
            resolve(case, base=case.source.base)
        except REFUSED as error:
            return relative(refusal_of(error), self.project.root)
        return None

    def request(self, case: Path, upto: str) -> RunRequest:
        """Return the walk of the study's own file to a stage, its run record written."""
        return RunRequest(
            case=str(self.project.path("study", self.name)),
            store=str(self.project.root / STORE_FOLDER),
            upto=upto,
            runs=str(self.project.root / RUNS_FOLDER),
        )

    def resolved(self) -> ResolvedCase | None:
        """Return the study resolved, or None where it does not resolve."""
        return self._resolved()

    # -- the run records ------------------------------------------------------------------

    def records(self) -> tuple[Path, ...]:
        """Return the study's run directories, the newest first."""
        return self.project.runs.newest_first(self.name, read=record_of)

    def runs(self) -> tuple[Path, ...]:
        """Return the records of the runs that reached their quantities, the newest first."""
        return tuple(d for d in self.records() if "qoi" in reached(d))


# -- what the tools show, without drawing ------------------------------------------------------

MODEL_PATHS = tuple(f"models.{kind}" for kind in MODEL_KINDS)
"""The paths of a study's three models, ``models.<kind>``."""

KIND_TITLES = {"molecular": "Molecular", "continuum": "Continuum", "physics": "Physics"}
"""Each kind of model's title."""

RECORD_KINDS = frozenset({"potential", "current", "conductance"})
"""The kinds of quantity Runs lists as scalars: the bias, the current and the conductance."""

RUNS_LISTED = 12
"""How many of a study's run records Runs lists, the newest first."""

PHYSICS_SHOWN: tuple[tuple[str, str], ...] = (
    ("physics.model", "Model"),
    ("physics.flow", "Flow"),
    ("electrolyte.parameters", "Parameter set"),
    ("electrolyte.concentration_M", "Concentration"),
    ("electrolyte.temperature_K", "Temperature"),
    ("boundary_conditions.bias_V", "Bias"),
    ("boundary_conditions.ground", "Grounded side"),
    ("numerics.stabilisation", "Stabilisation"),
)
"""The physics a study's Overview lists, by case path, each with its name."""

STAGE_WORDS = {
    **{stage: title[0].lower() + title[1:] for stage, title in STAGE_TITLES.items()},
    "case": "case",
    "materials": "materials",
    "solve": "solve",
    "qoi": "quantities",
    "report": "report",
}
"""Each stage's name in words, as a sweep's table of points lists what a point builds."""

SweepMode = Literal["every", "stepped", "sampled"]
SWEEP_MODES: dict[SweepMode, str] = {
    "every": "Every combination",
    "stepped": "Stepped list",
    "sampled": "Sample",
}
"""The three ways a sweep's rows make its points, with the title each shows."""

AxisForm = Literal["typed", "linear", "log", "symmetric"]
AXIS_FORMS: dict[AxisForm, str] = {
    "typed": "Typed",
    "linear": "Linear",
    "log": "Logarithmic",
    "symmetric": "Symmetric",
}
"""How an axis's values are made, with the title each way shows."""

METHODS: dict[str, str] = {"latin_hypercube": "Latin hypercube", "sobol": "Sobol"}
"""The methods a sample is drawn by, with the title each shows."""

MOST_POINTS = 10_000
"""The points of a sweep that the form writes at most: a plan of these takes about a minute."""

STEPS = "steps"
"""The name of a stepped list's one axis."""

SAMPLE = "sample"
"""The name of a sample's one axis, where its file gives it none."""


def first_sample() -> Sample:
    """Return the sample a sweep starts with, before it holds a range."""
    return Sample(method="latin_hypercube", count=8, seed=1, ranges={})
