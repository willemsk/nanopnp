"""What a project says of a model: its users, its origin, and what an edit of it reaches."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from nanopnp.io.case import FieldValue
from nanopnp.io.models import ModelKind, Origin

type _Role = Literal["study", "sweep", "fork", "copy"]


@dataclass(frozen=True)
class _Naming:
    # One place a file names a model: the model's kind and file, and the item naming it, whose
    # file, body, and the mapping or list and key holding the name let a caller rewrite it in place.
    kind: ModelKind
    target: Path
    role: _Role
    name: str
    location: Path
    body: dict[str, Any]
    holder: Any
    key: str | int


@dataclass(frozen=True)
class ModelUsers:
    """What uses a model, each by its name.

    Parameters
    ----------
    sweeps
        Each study whose sweep names the model.
    forks
        The linked variants that read their other values from the model.
    pairings
        The continuum models built alone over the model by choice.
    """

    studies: tuple[str, ...] = ()
    sweeps: tuple[str, ...] = ()
    forks: tuple[str, ...] = ()
    pairings: tuple[str, ...] = ()

    @property
    def any(self) -> bool:
        """Whether anything uses the model."""
        return bool(self.studies or self.sweeps or self.forks or self.pairings)

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "studies": list(self.studies),
            "sweeps": list(self.sweeps),
            "forks": list(self.forks),
            "pairings": list(self.pairings),
        }


@dataclass(frozen=True)
class BuiltOn:
    """What a model is built on.

    Parameters
    ----------
    source
        The model a fork follows, or None.
    copy_of
        The model a full copy was made from, or None.
    molecular
        The molecular model a continuum model is built alone over; None where it draws its own
        outline, the project holds none, or the model is of another kind.
    origin
        The source outside the project the model was taken from, or None.
    """

    source: str | None = None
    copy_of: str | None = None
    molecular: str | None = None
    origin: Origin | None = None

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "source": self.source,
            "copy_of": self.copy_of,
            "molecular": self.molecular,
            "origin": None if self.origin is None else self.origin.summary(),
        }


@dataclass(frozen=True)
class Impact:
    """What an edit of a model reaches.

    Parameters
    ----------
    studies
        The studies that name the model or a fork of it, by a sweep too.
    runs
        The folders, relative to the project, of the finished runs the edit makes out of date.
    """

    studies: tuple[str, ...] = ()
    runs: tuple[str, ...] = ()

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {"studies": list(self.studies), "runs": list(self.runs)}


@dataclass(frozen=True)
class SentBack:
    """What a fork's values, sent back, change in the model it follows.

    Parameters
    ----------
    values
        Each value the fork held, as its case path, the source's value, None where the source
        held none, and the fork's.
    studies
        The studies whose models the values change: the source's, and those of its other forks
        that do not hold every one of the values themselves. A study's sweep counts too.
    runs
        The folders, relative to the project, of the finished runs the values make out of date.
    """

    values: tuple[tuple[str, FieldValue, FieldValue], ...] = ()
    studies: tuple[str, ...] = ()
    runs: tuple[str, ...] = ()

    def summary(self) -> dict[str, Any]:
        """Return this record as plain data."""
        return {
            "values": [
                {"path": path, "source": source, "fork": fork} for path, source, fork in self.values
            ],
            "studies": list(self.studies),
            "runs": list(self.runs),
        }
