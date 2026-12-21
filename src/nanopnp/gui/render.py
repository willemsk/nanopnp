"""The charge map's render side: one spawned process writing each element's deployed charge."""

from __future__ import annotations

import logging
import multiprocessing
import queue as queue_module
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, TypeAlias

from nanopnp.core.errors import MissingFileError
from nanopnp.post.deployed import (
    ChargeQuantity,
    DeployedCoefficient,
    deployed_coefficient,
    element_means,
)

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from multiprocessing.process import BaseProcess
    from multiprocessing.queues import Queue

    from nanopnp.io.artefact import Artefact
    from nanopnp.io.case import SuppliedArtefact
    from nanopnp.io.resolved import ResolvedCase

logger = logging.getLogger(__name__)

__all__ = [
    "CHARGE_ELEMENTS_FILENAME",
    "CHI_ELEMENTS_FILENAME",
    "ELEMENTS_FILENAMES",
    "RENDER_STEPS",
    "VIEWER_DIRNAME",
    "ChargeRequest",
    "RenderFailed",
    "RenderProcess",
    "RenderStep",
    "RenderedElements",
    "render_charge_elements",
]

# Never an artefact and never hashed: a picture of a converged state is a view of a result (§5.3.2).
VIEWER_DIRNAME = "viewer"


@dataclass(frozen=True)
class RenderFailed:
    """Nothing was drawn; the message is the diagnostic."""

    error: str
    message: str


CHARGE_ELEMENTS_FILENAME = "charge.elements.npz"
"""The file under a run's ``viewer/`` holding each element's deployed charge."""

CHI_ELEMENTS_FILENAME = "chi.elements.npz"
"""The file under a run's ``viewer/`` holding each element's deployed solid fraction."""

ELEMENTS_FILENAMES: dict[ChargeQuantity, str] = {
    "charge": CHARGE_ELEMENTS_FILENAME,
    "chi": CHI_ELEMENTS_FILENAME,
}
"""Each quantity's file under a run's ``viewer/``: the two are drawn and kept side by side."""


@dataclass(frozen=True)
class ChargeRequest:
    """What the charge map asks for: each element's mean of a run's deployed charge or ``chi``.

    Parameters
    ----------
    store
        The project's store, read before the one the record names: a project moved or copied
        keeps its store and its records' old folder.
    """

    run: str
    quantity: ChargeQuantity = "charge"
    store: str | None = None


@dataclass(frozen=True)
class RenderedElements:
    """Each element's deployed coefficient was written; the file and what it holds.

    Parameters
    ----------
    limit
        The largest magnitude of the elements' means.
    """

    path: str
    quantity: ChargeQuantity
    name: str
    units: str
    limit: float
    elements: int


@dataclass(frozen=True)
class RenderStep:
    """A step of the drawing begun: its index from 1, the steps' count and what it does."""

    index: int
    count: int
    words: str


RENDER_STEPS = (
    "Reading the run",
    "Placing {what} on the mesh",
    "Averaging each element",
    "Writing the drawing",
)
"""The steps of a drawing on the mesh, in order; ``{what}`` names the quantity drawn."""

_PLACED: dict[ChargeQuantity, str] = {"charge": "the charge", "chi": "the solid fraction"}

RenderEvent: TypeAlias = RenderedElements | RenderFailed | RenderStep


def _recorded_artefact(
    run: Path, stage: str, *, needed: str | None, store: str | None = None
) -> Artefact | None:
    from nanopnp.io.runs import read_record
    from nanopnp.io.store import Store

    record = read_record(run)
    entry = record.artefacts.get(stage)
    named = record.store
    roots = [root for root in (store, named) if root is not None]
    if entry is None or not roots:
        return None
    artefact = next(
        (
            found
            for root in roots
            if (found := Store(Path(root)).get(entry.schema_, entry.hash)) is not None
        ),
        None,
    )
    if artefact is None and needed is not None:
        raise MissingFileError(
            f"{entry.schema_} {entry.hash[:12]} is not in the store at "
            f"{' or '.join(roots)}; the run record refers to {needed} that has been removed"
        )
    return artefact


def _resolved_run(run: Path) -> ResolvedCase:
    # Against the folder of the case file the run read, as open_run resolves it: a relative path
    # in the case, as its outline's, names a file beside that case, not beside the run.
    from nanopnp.pipeline.case import resolve
    from nanopnp.pipeline.run import read_run, recorded_base

    recorded = read_run(run)
    return resolve(recorded.document, base=recorded_base(recorded.manifest.inputs))


def _mesh_need(mesh: SuppliedArtefact | None) -> str | None:
    # Only a mesh supplied as a file is read without the stage-6 artefact.
    if mesh is None:
        return "a generated mesh"
    return "a stored mesh" if mesh.path is None else None


def _stage7_need(resolved: ResolvedCase) -> str | None:
    if resolved.deposits_charge:
        return "a deposited charge"
    if resolved.derives_eps_r:
        return "a derived solid fraction"
    return None


def _deployed(
    run: Path,
    quantity: ChargeQuantity,
    store: str | None,
    step: Callable[[int], None] = lambda _: None,
) -> DeployedCoefficient:
    # The run's artefacts, found and refused here; the coefficient is the library's.
    step(1)
    resolved = _resolved_run(run)
    mesh_artefact = _recorded_artefact(run, "mesh", needed=_mesh_need(resolved.mesh), store=store)
    if mesh_artefact is None and _mesh_need(resolved.mesh) is not None:
        raise MissingFileError(
            f"{run} records no stage-6 artefact, so there is no deployed mesh to draw on; run "
            "the build through 'charge' first"
        )
    stage7 = _stage7_need(resolved)
    charge_artefact = _recorded_artefact(run, "charge", needed=stage7, store=store)
    if stage7 is not None and charge_artefact is None:
        raise MissingFileError(
            f"{run} records no stage-7 artefact, and case {resolved.name!r} reads {stage7} from "
            "one; run the build through 'charge' first"
        )
    step(2)
    return deployed_coefficient(resolved, mesh_artefact, charge_artefact, quantity)


def render_charge_elements(
    request: ChargeRequest, posted: Callable[[RenderStep], None] | None = None
) -> RenderedElements:
    """Write each element's mean of a run's deployed charge or ``chi`` into its ``viewer/``.

    The means are :func:`nanopnp.post.deployed.element_means`'. ``posted`` is given each of
    :data:`RENDER_STEPS` as it begins.
    """

    def step(index: int) -> None:
        if posted is not None:
            words = RENDER_STEPS[index - 1].format(what=_PLACED[request.quantity])
            posted(RenderStep(index, len(RENDER_STEPS), words))

    run = Path(request.run)
    deployed = _deployed(run, request.quantity, request.store, step)
    step(3)
    means = element_means(deployed)
    step(4)
    directory = run / VIEWER_DIRNAME
    directory.mkdir(parents=True, exist_ok=True)
    path = means.write(directory / ELEMENTS_FILENAMES[request.quantity])
    return RenderedElements(
        path=str(path),
        quantity=request.quantity,
        name=means.name,
        units=means.units,
        limit=means.largest,
        elements=len(means.values),
    )


def _worker(request: ChargeRequest, events: Queue[RenderEvent]) -> None:
    try:
        events.put(render_charge_elements(request, events.put))
    except BaseException as error:
        events.put(RenderFailed(error=type(error).__qualname__, message=str(error)))


@dataclass
class RenderProcess:
    """One background render: start it, then drain what it posted."""

    request: ChargeRequest
    _process: BaseProcess | None = field(default=None, repr=False)
    _events: Queue[RenderEvent] | None = field(default=None, repr=False)
    # The child always ends by posting its drawing or its failure, after its steps, so an exit
    # before either was drained means it died unanswered.
    answered: bool = field(default=False, repr=False)

    def start(self) -> None:
        """Spawn the child and begin the render; raise RuntimeError if already started."""
        if self._process is not None:
            raise RuntimeError(
                "this RenderProcess has already been started; construct another one rather than "
                "restarting it, or its first render's events would be drained into the second"
            )
        context = multiprocessing.get_context("spawn")
        self._events = context.Queue()
        self._process = context.Process(
            target=_worker,
            args=(self.request, self._events),
            name=f"nanopnp-render-{self.request.quantity}-{Path(self.request.run).name}",
            daemon=True,
        )
        self._process.start()

    def drain(self) -> tuple[RenderEvent, ...]:
        """Return every event posted since the last call, oldest first."""
        if self._events is None:
            return ()
        found: list[RenderEvent] = []
        while True:
            try:
                found.append(self._events.get_nowait())
            except queue_module.Empty:
                self.answered = self.answered or any(
                    isinstance(event, RenderedElements | RenderFailed) for event in found
                )
                return tuple(found)

    @property
    def running(self) -> bool:
        """Whether the child is alive."""
        return self._process is not None and self._process.is_alive()

    def terminate(self, timeout: float = 1.0) -> None:
        """Stop the child and wait for it to go, killing it after ``timeout`` seconds.

        A superseded render must stop before a new one sweeps the shared ``viewer/`` directory.
        """
        if self._process is None:
            return
        if self._process.is_alive():
            self._process.terminate()
        self._process.join(timeout)
        if self._process.is_alive():
            self._process.kill()
            self._process.join(timeout)

    def join(self, timeout: float | None = None) -> None:
        """Wait for the child to exit."""
        if self._process is not None:
            self._process.join(timeout)
