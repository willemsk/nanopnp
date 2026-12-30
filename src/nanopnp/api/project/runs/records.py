"""What a project says of a run: whether it is out of date, and what a sweep's point came to."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from nanopnp.core.hashing import Canonicalisable
from nanopnp.io.case import FieldValue
from nanopnp.io.models import ModelKind

PointStatus = Literal["ok", "failed", "cancelled", "unread", "not_run"]
"""What a sweep's point came to: its member's status, a file that does not read, or no file."""

type _Change = tuple[ModelKind, str, str, FieldValue, FieldValue]


@dataclass(frozen=True)
class RebuildForecast:
    """What the rebuild of a run would do, as its record and the project's store stand.

    Parameters
    ----------
    builds
        The stages of the run whose result the store no longer holds, in the order it walked them.
    reuses
        The stages whose result the store holds.
    seconds
        The time that the stages of ``builds`` took as they were built; ``None`` where no run on
        record says that of each.
    key
        The hash of the run's manifest, which names the run that would be rebuilt.
    """

    builds: tuple[str, ...]
    reuses: tuple[str, ...]
    seconds: float | None
    key: str


@dataclass(frozen=True)
class Staleness:
    """What makes a run out of date: how its models read now against the case it recorded.

    Parameters
    ----------
    changes
        Each value that differs, as its model's kind, its model, its case path, the recorded
        value and the value now. A model file that no longer reads, and models that no longer
        form a case together, are each one change whose value now is the refusal.
    sets
        Each parameter set the run read that was changed or removed, relative to the project.
    missing
        Each recorded model the project no longer holds, as ``<kind>/<name>``.
    refused
        Those of ``changes`` whose value now is a refusal and not a value of the case.
    unread
        The refusal of the run's own case, such as one of an earlier release; empty where it reads.
    """

    changes: tuple[_Change, ...] = ()
    sets: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()
    refused: tuple[_Change, ...] = ()
    unread: str = ""

    @property
    def stale(self) -> bool:
        """Whether the run is out of date."""
        return bool(self.changes or self.sets or self.missing or self.unread)

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        keys = ("kind", "model", "path", "recorded", "now")
        return {
            "stale": self.stale,
            "changes": [dict(zip(keys, change, strict=True)) for change in self.changes],
            "sets": list(self.sets),
            "missing": list(self.missing),
            "unread": self.unread or None,
        }


@dataclass(frozen=True)
class DeletedStudy:
    """A study's name, with the runs and the sweeps of its own that the project keeps.

    Parameters
    ----------
    runs
        Its run folders, its sweeps' points among them.
    sweeps
        Its sweeps' folders.
    """

    name: str
    runs: tuple[Path, ...] = ()
    sweeps: tuple[Path, ...] = ()

    def __bool__(self) -> bool:
        return bool(self.runs or self.sweeps)


@dataclass(frozen=True)
class SweepPoint:
    """One point of a sweep's plan and what its member's file says it did.

    Parameters
    ----------
    refused
        Whether a failed point was refused, by its case or by a check, rather than broke off.
    error
        The member's diagnostic, or why its file does not read; None where neither is there.
    run
        The member's run folder, which may no longer be there.
    """

    index: int
    point_id: str
    assignments: Mapping[str, FieldValue]
    wave: int
    status: PointStatus
    refused: bool = False
    error: str | None = None
    run: Path | None = None
    quantities: Mapping[str, Canonicalisable] | None = None
    seconds: float | None = None
