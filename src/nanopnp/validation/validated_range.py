"""The validated range of a pore: the salts and biases at which its results were checked."""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, MissingFileError
from nanopnp.core.paths import VALIDATION_DIR

__all__ = ["RANGE_SCHEMA", "Grid", "Line", "ValidatedRange", "Verdict", "load_range"]

RANGE_SCHEMA: Literal["nanopnp/validated-range/v0.11"] = "nanopnp/validated-range/v0.11"

Verdict = Literal["pass", "miss", "refused"]

# A salt in M or a bias in V is read to this, because both are written in decimals.
_TOL = 1e-9

_Number = Annotated[float, Field(allow_inf_nan=False)]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Line(_Strict):
    """The judged biases of one salt, in rising order, and what was found at each.

    Parameters
    ----------
    quantities
        The quantity that stands furthest from its reference at each bias, for how far it may.
    differences
        That quantity's difference, relative, or in its unit for a transport number, a potential
        or a charge; none where the solve was refused.
    items
        The open item that holds each refused solve; empty where none is held.
    """

    concentration_M: _Number
    biases_V: tuple[_Number, ...]
    verdicts: tuple[Verdict, ...]
    quantities: tuple[str | None, ...]
    differences: tuple[_Number | None, ...]
    items: tuple[str | None, ...] = ()

    @model_validator(mode="after")
    def _one_of_each(self) -> Line:
        counts = {len(self.verdicts), len(self.quantities), len(self.differences)}
        if self.items:
            counts.add(len(self.items))
        if counts != {len(self.biases_V)} or not self.biases_V:
            raise ValueError("Each bias of a line needs one verdict, quantity and difference.")
        if list(self.biases_V) != sorted(set(self.biases_V)):
            raise ValueError("The biases of a line must rise.")
        return self

    def passes(self, bias_V: float) -> bool:
        """Return whether the nearest judged bias on each side passes, or the one at the bias."""
        at = _around(self.biases_V, bias_V)
        return at is not None and all(self.verdicts[index] == "pass" for index in at)


class Grid(_Strict):
    """The judged salts of one comparison, in rising order."""

    lines: tuple[Line, ...]

    @model_validator(mode="after")
    def _rising(self) -> Grid:
        salts = [line.concentration_M for line in self.lines]
        if salts != sorted(set(salts)):
            raise ValueError("The salts of a grid must rise.")
        return self

    def covers(self, concentration_M: float, bias_V: float) -> bool:
        """Return whether every judged point around a salt and a bias passes.

        Those are the nearest judged bias on each side, or the one at the bias itself, at the
        nearest judged salt on each side, or at the salt itself. A refused solve does not pass.
        Nothing lies inside beyond the lowest or the highest salt or bias.
        """
        at = _around([line.concentration_M for line in self.lines], concentration_M)
        return at is not None and all(self.lines[index].passes(bias_V) for index in at)


class ValidatedRange(_Strict):
    """Where a pore's results agree with its measured currents, and with the published simulation.

    Parameters
    ----------
    commit
        The commit that the compared results were solved on.
    measured
        The verdict of each measured current.
    published
        The verdict of each point that was compared with the published simulation. A point that
        was compared before the tolerances were made passes or misses on its in-pore averages
        alone: its current, transport number and water flow are not judged, and may lie outside
        their tolerances.
    """

    schema_id: Literal["nanopnp/validated-range/v0.11"] = Field(alias="schema")
    pore: str
    species: tuple[str, ...]
    temperature_K: _Number
    commit: str
    measured: Grid
    published: Grid


def _around(places: list[float] | tuple[float, ...], at: float) -> set[int] | None:
    # The index of the place at the value, or of the nearest on each side; None beyond either end.
    below = [index for index, place in enumerate(places) if place <= at + _TOL]
    above = [index for index, place in enumerate(places) if place >= at - _TOL]
    if not (below and above):
        return None
    exact = set(below) & set(above)
    return exact or {below[-1], above[0]}


def load_range(name: str) -> ValidatedRange:
    """Read the validated range of a pore by its name.

    Raises
    ------
    MissingFileError
        If no range of that name is installed.
    InvalidValueError
        If the file does not read.
    """
    path = VALIDATION_DIR / f"{name}.yaml"
    if not path.is_file():
        raise MissingFileError(f"No validated range of the pore {name} is in {VALIDATION_DIR}.")
    try:
        return ValidatedRange.model_validate(load_yaml(path.read_text(encoding="utf-8")))
    except ValidationError as error:
        raise InvalidValueError(
            f"The validated range does not read: {error}", file=str(path)
        ) from error
