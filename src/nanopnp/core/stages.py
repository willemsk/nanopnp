"""The stage protocol, and the registry that introspects stages without importing them."""

from __future__ import annotations

import importlib
import math
from collections.abc import Mapping, Sequence
from dataclasses import KW_ONLY, dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Literal, Protocol, TypeAlias, runtime_checkable

from nanopnp.core.errors import (
    EXIT_CANCELLED,
    EXIT_CASE,
    EXIT_UNEXPECTED,
    InvalidValueError,
    NanopnpError,
)
from nanopnp.core.registry import Registry

__all__ = [
    "FIGURE_FREE",
    "STAGES",
    "STAGE_WORDS",
    "ArtefactHook",
    "CancelFlag",
    "CancelToken",
    "Cancelled",
    "ContributesDeviations",
    "Forecastable",
    "MissingExtraError",
    "NotBuilt",
    "Progress",
    "RecordsManifest",
    "SolveHook",
    "SolveReporting",
    "Stage",
    "StageDescription",
    "StageEntry",
    "StageHook",
    "StageIdentifier",
    "StageName",
    "StageNameLiteral",
    "StageOption",
    "check_cancelled",
    "create",
    "describe",
    "descriptions",
    "draw",
    "figure_target",
    "register_figure",
    "report",
    "walk_order",
]


class StageName(StrEnum):
    """Canonical identifiers of all built-in pipeline stages."""

    CASE = "case"
    STRUCTURE = "structure"
    DENSITY = "density"
    SYMMETRY = "symmetry"
    CONTOUR = "contour"
    REGION = "region"
    MESH = "mesh"
    PROTONATION = "protonation"
    CHARGE = "charge"
    MATERIALS = "materials"
    SOLVE = "solve"
    QOI = "qoi"
    REPORT = "report"


StageNameLiteral: TypeAlias = Literal[
    "case",
    "structure",
    "density",
    "symmetry",
    "contour",
    "region",
    "mesh",
    "protonation",
    "charge",
    "materials",
    "solve",
    "qoi",
    "report",
]
StageIdentifier: TypeAlias = StageName | StageNameLiteral

STAGE_WORDS: Mapping[str, str] = {
    "case": "case",
    "structure": "ensemble",
    "density": "density",
    "symmetry": "reduction to (r, z)",
    "contour": "outline",
    "region": "region",
    "mesh": "mesh",
    "protonation": "protonation",
    "charge": "charge map",
    "materials": "materials",
    "solve": "solve",
    "qoi": "quantities",
    "report": "report",
}
"""Each stage's name in words, as a user reads what a run builds."""

StageOption: TypeAlias = Any

if TYPE_CHECKING:  # pragma: no cover - imported for annotations only
    # ``io`` depends on ``core``, never the reverse at run time
    from matplotlib.figure import Figure

    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.artefact import Artefact, StageInputs
    from nanopnp.io.defaults import ContributedDeviation
    from nanopnp.io.manifest import ManifestRecord


class Cancelled(NanopnpError):  # noqa: N818 - see the docstring: this is not a failure
    """A stage was cancelled through its cancel token and did not finish; not a failure."""

    exit_code = EXIT_CANCELLED


class Progress(Protocol):
    """Called by a running stage with its completion fraction and a message."""

    def __call__(self, fraction: float, message: str) -> None:
        """Report ``fraction`` in [0, 1], monotonically, ending at 1."""


class StageHook(Protocol):
    """Called before each stage of a pipeline walk, with the stage's position."""

    def __call__(self, name: str, index: int, total: int) -> None:
        """Report that stage ``index`` of ``total`` (0-based) is about to run."""


class SolveHook(Protocol):
    """Called by the solve with each continuation rung and each Newton step."""

    def rung(
        self, name: str, stage: int, index: int, total: int, reporting: bool, tolerance: float
    ) -> None:
        """Report that rung ``index`` of ``total`` (0-based) is about to be solved."""

    def step(
        self,
        iteration: int,
        residual: float,
        update: float,
        damping: float,
        trials: int,
        forced: bool,
    ) -> None:
        """Report one accepted Newton step of the rung most recently announced."""

    def rung_solved(self, name: str, seconds: float, iterations: int) -> None:
        """Report that the rung most recently announced is solved, in ``seconds``."""


class ArtefactHook(Protocol):
    """Called after each stage of a pipeline walk, once its artefact is in the store."""

    def __call__(self, name: str, schema: str, hash: str, cached: bool) -> None:
        """Report that stage ``name`` produced artefact ``(schema, hash)``."""


@runtime_checkable
class SolveReporting(Protocol):
    """A stage that accepts a progress hook, which is not part of its artefact key."""

    def with_solve_hook(self, hook: SolveHook) -> Stage:
        """Return a copy of this stage that reports through ``hook``."""


@runtime_checkable
class ContributesDeviations(Protocol):
    """A stage that tells the departures from the validated model that its artefact carries."""

    def deviations(self, inputs: StageInputs) -> tuple[ContributedDeviation, ...]:
        """Return the departures, read from the stage's own artefact in ``inputs``."""


@runtime_checkable
class RecordsManifest(Protocol):
    """A stage that states what it records in the run's manifest."""

    def manifest_record(self, inputs: StageInputs) -> ManifestRecord:
        """Return the record, read from the stage's own artefact in ``inputs``."""


@runtime_checkable
class CancelToken(Protocol):
    """Asked by a running stage whether the caller has asked it to stop."""

    def cancelled(self) -> bool:
        """Return whether the stage should raise ``Cancelled``."""


class CancelFlag:
    """A cancel token a caller sets from another thread."""

    def __init__(self) -> None:
        self._cancelled = False

    def cancel(self) -> None:
        """Ask the running stage to stop at its next check."""
        self._cancelled = True

    def cancelled(self) -> bool:
        """Return whether the stage should raise ``Cancelled``."""
        return self._cancelled


def check_cancelled(cancel: CancelToken | None, where: str) -> None:
    """Raise Cancelled if ``cancel`` has been set; ``where`` names the step about to run."""
    if cancel is not None and cancel.cancelled():
        raise Cancelled(f"The run was cancelled before {where}.")


def report(progress: Progress | None, fraction: float, message: str) -> None:
    """Call ``progress`` if there is one, clamping the fraction into [0, 1]."""
    if progress is not None:
        progress(min(1.0, max(0.0, fraction)), message)


class NotBuilt(NanopnpError):  # noqa: N818 - a forecast's question, not a failure
    """A forecast reached into the payload of an upstream artefact that no stage has built yet.

    Exit 1: a forecast's question, which the forecast that asks it catches: it marks a payload
    no stage has built yet, and no command reaches it.
    """

    exit_code = EXIT_UNEXPECTED


@runtime_checkable
class Forecastable(Protocol):
    """A stage that can say what moves its artefact before its upstream artefacts exist."""

    def forecast_parameters(self, inputs: StageInputs) -> Mapping[str, Canonicalisable]:
        """Return what the stage's key reads, with the hashes of the upstream artefacts it reads.

        The key is read without any upstream payload, and nothing else of the case enters it.
        """


@dataclass(frozen=True)
class StageDescription:
    """What a stage takes, produces and is called, without importing it.

    Parameters
    ----------
    needs_section
        The case section the stage reads, or None.
    weight
        The stage's share of a walk's progress; finite and positive.
    """

    name: str
    number: int
    title: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    artefact_schema: str
    _: KW_ONLY
    takes_workspace: bool
    takes_store: bool
    key_is_artefact: bool
    weight: float
    needs_section: str | None
    optional_inputs: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "name", str(self.name))

    def summary(self) -> dict[str, Any]:
        """Return this description as plain data, for the CLI and the GUI."""
        return {
            "name": self.name,
            "number": self.number,
            "title": self.title,
            "inputs": list(self.inputs),
            "outputs": list(self.outputs),
            "artefact_schema": self.artefact_schema,
            "takes_workspace": self.takes_workspace,
            "takes_store": self.takes_store,
            "key_is_artefact": self.key_is_artefact,
            "weight": self.weight,
            "needs_section": self.needs_section,
            "optional_inputs": list(self.optional_inputs),
        }


class Stage(Protocol):
    """One pipeline stage: typed inputs to a hashed artefact."""

    name: str

    def describe(self) -> StageDescription:
        """Return the registry's description of this stage."""

    def key(self, inputs: StageInputs) -> Artefact:
        """Return the artefact ``run`` will produce, without its payload."""

    def run(
        self,
        inputs: StageInputs,
        *,
        progress: Progress | None = None,
        cancel: CancelToken | None = None,
    ) -> Artefact:
        """Run the stage and return its artefact."""


@dataclass(frozen=True)
class StageEntry:
    """One registry row: a description, and where the implementation lives."""

    description: StageDescription
    target: str
    extra: str | None = None
    figure: str | None = None


class MissingExtraError(NanopnpError):
    """Raised when a registered stage needs an optional extra that is not installed.

    Parameters
    ----------
    name
        The module whose import failed, where one did.
    """

    exit_code = EXIT_CASE

    def __init__(
        self,
        message: str = "",
        *,
        name: str | None = None,
        case_paths: Sequence[str] = (),
        file: str | None = None,
        rule: Sequence[str] = (),
    ) -> None:
        super().__init__(message, case_paths=case_paths, file=file, rule=rule)
        self.name = name


_FIGURES: dict[str, str] = {}

FIGURE_FREE: frozenset[str] = frozenset({"case", "report"})


def _checked_target(target: str, what: str) -> None:
    if target.count(":") != 1:
        raise InvalidValueError(
            f"The {what} target is {target!r}. It must have the form 'module:attribute'."
        )


def _admit(name: str, entry: StageEntry) -> None:
    description = entry.description
    if description.name != name:
        raise InvalidValueError(
            f"The stage {description.name!r} is registered under the name {name!r}. "
            "Register a stage under its own name."
        )
    _checked_target(entry.target, "stage")
    if entry.figure is not None:
        _checked_target(entry.figure, "stage figure")
    for needed in description.inputs:
        if needed != "case_path" and STAGES.find(needed) is None:
            raise InvalidValueError(
                f"The stage {name!r} takes the input {needed!r}, which is neither "
                "'case_path' nor a stage registered before it. The walk runs the stages in the "
                "order they are registered. Register its inputs first."
            )
    stray = [each for each in description.optional_inputs if each not in description.inputs]
    if stray:
        raise InvalidValueError(
            f"The stage {name!r} declares the optional input {stray[0]!r}, which is "
            f"not one of its inputs {description.inputs}."
        )
    if not (math.isfinite(description.weight) and description.weight > 0):
        raise InvalidValueError(
            f"The stage {name!r} has the progress weight {description.weight!r}. A "
            "weight must be finite and positive."
        )


STAGES: Registry[StageEntry] = Registry("stage", admit=_admit)
"""The pipeline's stages, in registration order, which is the walk's order (section 5.5)."""


def register_figure(schema: str, target: str) -> None:
    """Register the figure of an artefact no stage emits, such as a sweep's dataset."""
    _checked_target(target, "figure")
    _FIGURES[schema] = target


def figure_target(schema: str) -> str | None:
    """Return the ``module:function`` that draws artefacts of ``schema``, or None."""
    for _, entry in STAGES.items():  # noqa: PERF102 - a registry has no values()
        if entry.description.artefact_schema == schema and entry.figure is not None:
            return entry.figure
    return _FIGURES.get(schema)


def draw(
    artefact: Artefact, inputs: StageInputs | None = None, *, scale: float = 1.0
) -> Figure | None:
    """Draw ``artefact`` with its registered figure, enlarged by ``scale``; None where it has none.

    Raises
    ------
    MissingExtraError
        Matplotlib is not installed; the message names the ``plot`` extra.
    """
    target = figure_target(artefact.schema)
    if target is None:
        return None
    module_name, _, attribute = target.partition(":")
    function = getattr(importlib.import_module(module_name), attribute)
    try:
        figure: Figure = function(artefact, inputs)
    except ModuleNotFoundError as error:
        missing = error.name or ""
        if missing != "matplotlib" and not missing.startswith("matplotlib."):
            raise
        raise MissingExtraError(
            f"A figure of {artefact.schema!r} needs the 'plot' extra, and {missing!r} is "
            "not installed. Install the extras with `uv sync --all-extras`.",
            name=missing,
        ) from error
    if scale != 1.0:
        width, height = figure.get_size_inches()
        figure.set_size_inches(width * scale, height * scale)
    return figure


def walk_order() -> tuple[str, ...]:
    """Return every registered stage name in registration order, which is a dependency order."""
    return STAGES.order()


def descriptions() -> tuple[StageDescription, ...]:
    """Return every registered stage's description, by pipeline number and then registration."""
    order = {name: index for index, name in enumerate(STAGES.order())}
    return tuple(
        sorted(
            (entry.description for _, entry in STAGES.items()),
            key=lambda d: (d.number, order[d.name]),
        )
    )


def describe(name: StageIdentifier | str) -> StageDescription:
    """Return one stage's description without importing its module; refuse an unregistered one."""
    return STAGES.get(str(name)).description


def create(name: StageIdentifier | str, **kwargs: StageOption) -> Stage:
    """Import a stage's module and construct it with ``kwargs``; refuse an unregistered one."""
    entry = STAGES.get(str(name))
    module_name, _, attribute = entry.target.partition(":")
    try:
        module = importlib.import_module(module_name)
    except ModuleNotFoundError as error:
        missing = error.name or ""
        if entry.extra is None or missing == "nanopnp" or missing.startswith("nanopnp."):
            raise
        raise MissingExtraError(
            f"The stage {name!r} needs the {entry.extra!r} extra. Importing {module_name} "
            f"failed because {missing!r} is not installed. Install the extras with "
            "`uv sync --all-extras`.",
            name=missing,
        ) from error
    factory = getattr(module, attribute)
    stage: Stage = factory(**kwargs)
    return stage


def _register_builtins() -> None:
    # Registration order is the walk's order; stage 9 comes first, every stage consumes its case.
    STAGES.register(
        StageName.CASE,
        StageEntry(
            StageDescription(
                name=StageName.CASE,
                number=9,
                title="Case assembly",
                inputs=("case_path",),
                outputs=("resolved case document",),
                artefact_schema="nanopnp/case/v0.10",
                takes_workspace=False,
                takes_store=False,
                key_is_artefact=True,
                # Weights are shares of a walk's progress; the solve is the run, and equal weights
                # would hold a progress bar near its end for the whole ladder.
                weight=0.01,
                needs_section=None,
                optional_inputs=(),
            ),
            "nanopnp.pipeline.case:CaseStage",
        ),
    )
    STAGES.register(
        StageName.STRUCTURE,
        StageEntry(
            StageDescription(
                name=StageName.STRUCTURE,
                number=1,
                title="Structure ingestion and alignment",
                inputs=("case",),
                outputs=("aligned ensemble", "Cn axis on z at r = 0", "symmetry-gate record"),
                artefact_schema="nanopnp/structure/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.05,
                needs_section="structure",
                optional_inputs=(),
            ),
            "nanopnp.structure.stage:StructureStage",
            extra="structure",
            figure="nanopnp.plot.figures:structure_figure",
        ),
    )
    STAGES.register(
        StageName.PROTONATION,
        StageEntry(
            StageDescription(
                name=StageName.PROTONATION,
                number=7,
                title="Protonation",
                inputs=("case", "structure"),
                outputs=(
                    "per-frame atom table with charges and radii",
                    "Q_net per frame",
                    "titratable residue states",
                ),
                artefact_schema="nanopnp/protonation/v0.5",
                takes_workspace=True,
                # Each frame is stored under its own key, so a changed frame selection re-protonates
                # only the added frames.
                takes_store=True,
                key_is_artefact=False,
                # About a minute per frame of a ClyA dodecamer, PROPKA included.
                weight=1.0,
                needs_section=None,
                optional_inputs=("structure",),
            ),
            # No extra: inputs.pqr runs without PDB2PQR, imported only when the stage protonates.
            "nanopnp.charge.protonation:ProtonationStage",
            figure="nanopnp.plot.figures:protonation_figure",
        ),
    )
    STAGES.register(
        StageName.DENSITY,
        StageEntry(
            StageDescription(
                name=StageName.DENSITY,
                number=2,
                title="Density map",
                inputs=("case", "structure", "protonation"),
                outputs=("ensemble-mean union density on a canonical 3D grid", "radius-set record"),
                artefact_schema="nanopnp/density/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                # Stage 2 deposits every frame's atoms: seconds for a crystal, minutes for an
                # ensemble.
                weight=0.2,
                needs_section="structure",
                # Read only when geometry.density.atoms is protonated.
                optional_inputs=("protonation",),
            ),
            "nanopnp.density.stage:DensityStage",
            figure="nanopnp.plot.figures:density_figure",
        ),
    )
    STAGES.register(
        StageName.SYMMETRY,
        StageEntry(
            StageDescription(
                name=StageName.SYMMETRY,
                number=3,
                title="Symmetry reduction to (r, z)",
                inputs=("case", "density"),
                outputs=("(r, z) mean", "Cn-averaged and raw azimuthal variance"),
                artefact_schema="nanopnp/reduced/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.05,
                needs_section="structure",
                optional_inputs=(),
            ),
            "nanopnp.symmetry.stage:SymmetryStage",
            figure="nanopnp.plot.figures:symmetry_figure",
        ),
    )
    STAGES.register(
        StageName.CONTOUR,
        StageEntry(
            StageDescription(
                name=StageName.CONTOUR,
                number=4,
                title="Contour extraction and conditioning",
                inputs=("case", "structure", "symmetry"),
                outputs=(
                    "conditioned closed polyline, a nanopnp/profile/v0.5 document",
                    "conditioning and gate record",
                    "probe-radius profile",
                ),
                artefact_schema="nanopnp/profile/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.03,
                needs_section="structure",
                optional_inputs=(),
            ),
            "nanopnp.geometry.contour:ContourStage",
            extra="structure",
            figure="nanopnp.plot.figures:contour_figure",
        ),
    )
    STAGES.register(
        StageName.REGION,
        StageEntry(
            StageDescription(
                name=StageName.REGION,
                number=5,
                title="CAD assembly",
                inputs=("case", "contour"),
                outputs=(
                    "tagged (r, z) region, a nanopnp/region/v0.5 record",
                    "membrane inner edge and junction-gate record",
                ),
                artefact_schema="nanopnp/region/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.01,
                needs_section=None,
                optional_inputs=("contour",),
            ),
            "nanopnp.geometry.region:RegionStage",
            figure="nanopnp.plot.figures:region_figure",
        ),
    )
    STAGES.register(
        StageName.MESH,
        StageEntry(
            StageDescription(
                name=StageName.MESH,
                number=6,
                title="Mesh",
                inputs=("case", "region"),
                outputs=("tagged mesh", "element-quality report", "size-field record"),
                artefact_schema="nanopnp/mesh/v0.5",
                takes_workspace=True,
                # A mesh named by its store hash is the stored stage-6 artefact itself.
                takes_store=True,
                key_is_artefact=False,
                # Generating a mesh takes 6-8 s on the reference profile.
                weight=0.05,
                needs_section=None,
                optional_inputs=("region",),
            ),
            "nanopnp.mesh.stage:MeshStage",
            figure="nanopnp.plot.figures:mesh_figure",
        ),
    )
    STAGES.register(
        StageName.CHARGE,
        StageEntry(
            StageDescription(
                name=StageName.CHARGE,
                number=7,
                title="Charge assembly",
                inputs=("case", "mesh", "protonation", "region"),
                outputs=(
                    "fixed-charge field, deposited on the mesh or supplied",
                    "export lattice, a nanopnp/field/v0.5 document",
                    "dielectric solid fraction",
                    "charge-conservation report",
                ),
                artefact_schema="nanopnp/fields/v0.5",
                takes_workspace=True,
                # The export lattice is keyed without the mesh, so a mesh-convergence sweep
                # re-deposits without re-summing.
                takes_store=True,
                key_is_artefact=False,
                weight=0.2,
                needs_section=None,
                optional_inputs=("protonation", "region"),
            ),
            "nanopnp.charge.stage:FieldStage",
            figure="nanopnp.plot.figures:charge_figure",
        ),
    )
    STAGES.register(
        StageName.MATERIALS,
        StageEntry(
            StageDescription(
                name=StageName.MATERIALS,
                number=8,
                title="Materials",
                inputs=("case",),
                outputs=("electrolyte", "correction models", "resolved coefficient set"),
                artefact_schema="nanopnp/materials/v0.5",
                takes_workspace=False,
                takes_store=False,
                key_is_artefact=True,
                weight=0.01,
                needs_section=None,
                optional_inputs=(),
            ),
            "nanopnp.materials.stage:MaterialsStage",
            figure="nanopnp.plot.figures:materials_figure",
        ),
    )
    STAGES.register(
        StageName.SOLVE,
        StageEntry(
            StageDescription(
                name=StageName.SOLVE,
                number=10,
                title="Solve",
                inputs=("case", "charge", "materials", "mesh"),
                outputs=("converged fields", "iteration history"),
                artefact_schema="nanopnp/solution/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.75,
                needs_section=None,
                optional_inputs=("charge",),
            ),
            "nanopnp.solve.stage:SolveStage",
            figure="nanopnp.plot.figures:solve_figure",
        ),
    )
    STAGES.register(
        StageName.QOI,
        StageEntry(
            StageDescription(
                name=StageName.QOI,
                number=11,
                title="Quantities of interest",
                inputs=("case", "charge", "mesh", "solve"),
                outputs=("scalar quantities of interest", "route-agreement record"),
                artefact_schema="nanopnp/qoi/v0.5",
                takes_workspace=False,
                takes_store=False,
                key_is_artefact=False,
                weight=0.08,
                needs_section=None,
                optional_inputs=("charge",),
            ),
            "nanopnp.post.stage:QoIStage",
            figure="nanopnp.plot.figures:qoi_figure",
        ),
    )
    STAGES.register(
        StageName.REPORT,
        StageEntry(
            StageDescription(
                name=StageName.REPORT,
                number=12,
                title="Report",
                inputs=("case", "charge", "mesh", "qoi", "solve"),
                outputs=("field export", "run record"),
                artefact_schema="nanopnp/report/v0.5",
                takes_workspace=True,
                takes_store=False,
                key_is_artefact=False,
                weight=0.04,
                needs_section=None,
                optional_inputs=("charge",),
            ),
            "nanopnp.post.stage:ReportStage",
        ),
    )
    # The sweep's dataset is emitted by no stage, so its figure is registered by schema; ``core``
    # does not import ``io`` at run time, so the schema is a literal.
    register_figure("nanopnp/sweep/v0.5", "nanopnp.plot.figures:sweep_figure")


_register_builtins()
