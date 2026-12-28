"""A sweep member's record: its dataset row and its file in the sweep directory."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from nanopnp.core.errors import EXIT_OK
from nanopnp.core.hashing import Canonicalisable, canonical
from nanopnp.io.store import atomic_write_bytes
from nanopnp.numerics.gates import GateViolationError
from nanopnp.post.qoi import RouteDisagreementError

__all__ = [
    "MEMBERS_DIRNAME",
    "THREAD_VARIABLES",
    "MemberResult",
    "member_from_row",
    "pin_threads",
    "refusal_by_gate",
]

MEMBERS_DIRNAME = "members"

THREAD_VARIABLES: tuple[str, ...] = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
)


def pin_threads(count: int = 1) -> dict[str, str]:
    """Pin the linear-algebra thread counts to ``count``, one by default; return what was set.

    It acts only in a process that has not yet loaded NumPy or NGSolve, as a fresh worker.
    """
    for variable in THREAD_VARIABLES:
        os.environ[variable] = str(count)
    return {variable: os.environ[variable] for variable in THREAD_VARIABLES}


@dataclass(frozen=True)
class MemberResult:
    """What one member did, as its dataset row and as its own file on disk.

    Parameters
    ----------
    status
        ok, failed or cancelled.
    error
        The diagnostic, verbatim, or None.
    refusal
        What a gate refused, where one did: the gate, the quantity, its value, its place in nm
        and the gate's words; see :func:`refusal_by_gate`. A solve that a gate stops on its way
        from a neighbour's state begins again from scratch, so this is the solve from scratch's.
    start_refusal
        What a gate refused of the solve from the neighbour's state before that, in the same form.
    warm_start
        The solve's start, of a member that has a solution, whether or not it is ``ok``.
    """

    index: int
    point_id: str
    assignments: Mapping[str, Canonicalisable]
    wave: int
    status: str
    exit_class: int = EXIT_OK
    error: str | None = None
    quantities: Mapping[str, Canonicalisable] | None = None
    directory: str | None = None
    manifest: str | None = None
    solution: str | None = None
    seconds: float = 0.0
    iterations: int | None = None
    cached: bool = False
    warm_start: Mapping[str, Canonicalisable] | None = None
    wall_distance: Mapping[str, Canonicalisable] | None = None
    route_agreement: float | None = None
    elements: int | None = None
    refusal: Mapping[str, Canonicalisable] | None = None
    start_refusal: Mapping[str, Canonicalisable] | None = None

    def row(self) -> dict[str, Canonicalisable]:
        """Return this member's dataset row."""
        row: dict[str, Canonicalisable] = {
            "index": self.index,
            "id": self.point_id,
            "assignments": dict(self.assignments),
            "wave": self.wave,
            "status": self.status,
            "exit_class": self.exit_class,
            "error": self.error,
            "quantities": None if self.quantities is None else dict(self.quantities),
            "directory": self.directory,
            "manifest": self.manifest,
            "solution": self.solution,
            "seconds": self.seconds,
            "iterations": self.iterations,
            "cached": self.cached,
            "warm_start": None if self.warm_start is None else dict(self.warm_start),
            "wall_distance": None if self.wall_distance is None else dict(self.wall_distance),
            "route_agreement": self.route_agreement,
        }
        if self.elements is not None:
            # Only where counted, so a sweep that asks no mesh error keeps its rows' keys.
            row["elements"] = self.elements
        if self.refusal is not None:
            row["refusal"] = dict(self.refusal)
        if self.start_refusal is not None:
            row["start_refusal"] = dict(self.start_refusal)
        return row

    def write(self, directory: Path) -> Path:
        """Write this member's record into the sweep's members/ directory, atomically."""
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{self.index:06d}.json"
        atomic_write_bytes(path, canonical(self.row()) + b"\n")
        return path


def refusal_by_gate(error: BaseException | None) -> dict[str, Canonicalisable] | None:
    """Return what a gate of the solve or of the currents refused, or None for another failure.

    A gate that checks a whole solution, as the agreement of the two current routes, gives no
    place.
    """
    if isinstance(error, GateViolationError):
        place = error.location or ()
        r_nm, z_nm = place if len(place) == 2 else (None, None)
        return {
            "gate": error.gate,
            "quantity": error.quantity,
            "value": error.value,
            "r_nm": r_nm,
            "z_nm": z_nm,
            "text": str(error),
        }
    if isinstance(error, RouteDisagreementError):
        quantity, value = error.numbers[0]
        return {
            "gate": error.criterion,
            "quantity": quantity,
            "value": value,
            "r_nm": None,
            "z_nm": None,
            "text": str(error),
        }
    return None


def member_from_row(row: Mapping[str, Canonicalisable]) -> MemberResult:
    """Rebuild a member's record from a row, such as a worker's return value or a file."""
    return MemberResult(
        index=int(row["index"]),
        point_id=str(row["id"]),
        assignments=dict(row["assignments"]),
        wave=int(row["wave"]),
        status=str(row["status"]),
        exit_class=EXIT_OK if row["exit_class"] is None else int(row["exit_class"]),
        error=None if row["error"] is None else str(row["error"]),
        quantities=None if row["quantities"] is None else dict(row["quantities"]),
        directory=None if row["directory"] is None else str(row["directory"]),
        manifest=None if row["manifest"] is None else str(row["manifest"]),
        solution=None if row["solution"] is None else str(row["solution"]),
        seconds=float(row["seconds"]),
        iterations=None if row.get("iterations") is None else int(row["iterations"]),
        cached=bool(row["cached"]),
        warm_start=None if row["warm_start"] is None else dict(row["warm_start"]),
        wall_distance=None if row["wall_distance"] is None else dict(row["wall_distance"]),
        route_agreement=(None if row["route_agreement"] is None else float(row["route_agreement"])),
        elements=None if row.get("elements") is None else int(row["elements"]),
        refusal=None if row.get("refusal") is None else dict(row["refusal"]),
        start_refusal=None if row.get("start_refusal") is None else dict(row["start_refusal"]),
    )
