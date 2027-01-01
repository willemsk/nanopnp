"""The misses that a ruling accepts, each with its size: a new or a larger one still fails."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError
from nanopnp_dev.comparison.sets import Model

__all__ = [
    "ACCEPTED_FILE",
    "ACCEPTED_SCHEMA",
    "ROOM",
    "Accepted",
    "Miss",
    "Ruling",
    "read_accepted",
]

ACCEPTED_SCHEMA: Literal["nanopnp/comparison-accepted/v0.11"] = "nanopnp/comparison-accepted/v0.11"

ACCEPTED_FILE = Path(__file__).with_name("accepted.yaml")

ROOM = 0.01
"""How far past its listed size an accepted miss may stand, as a share of the quantity's mark.

It covers the sizes' rounding to four digits and the solver's own scatter between machines.
"""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Miss(_Strict):
    """One quantity's miss at one solve; ``difference`` is signed and in a verdict's own unit."""

    model: Model
    concentration_M: float
    bias_V: float
    quantity: str
    difference: float

    @property
    def place(self) -> tuple[Model, float, float, str]:
        """What names the miss."""
        return (self.model, self.concentration_M, self.bias_V, self.quantity)


class Ruling(_Strict):
    """The misses that one ruling accepts.

    Parameters
    ----------
    cause
        The likely cause, and whether a run has tested it.
    """

    ruling: str
    cause: str
    misses: tuple[Miss, ...]


class Accepted(_Strict):
    """Every accepted miss of the comparison with the paper."""

    schema_id: Literal["nanopnp/comparison-accepted/v0.11"] = Field(
        alias="schema", default=ACCEPTED_SCHEMA
    )
    rulings: tuple[Ruling, ...] = ()

    @model_validator(mode="after")
    def _each_once(self) -> Accepted:
        places = [miss.place for ruling in self.rulings for miss in ruling.misses]
        if len(places) != len(set(places)):
            raise ValueError("A miss is listed twice.")
        return self

    def ruling_on(
        self, place: tuple[Model, float, float, str], difference: float, allowed: float
    ) -> str | None:
        """Return the ruling that accepts a miss of this size; None where none does.

        A miss on the other side of the reference, or a larger one, is another miss.
        """
        for ruling in self.rulings:
            for miss in ruling.misses:
                if miss.place == place:
                    same_side = difference * miss.difference > 0.0
                    within = abs(difference) <= abs(miss.difference) + ROOM * allowed
                    return ruling.ruling if same_side and within else None
        return None

    def causes(self) -> dict[str, str]:
        """Return each ruling's likely cause."""
        return {ruling.ruling: ruling.cause for ruling in self.rulings}


def read_accepted(path: Path = ACCEPTED_FILE) -> Accepted:
    """Read the committed list of accepted misses.

    Raises
    ------
    InvalidValueError
        If the file does not read.
    """
    try:
        return Accepted.model_validate(load_yaml(path.read_text(encoding="utf-8")))
    except ValidationError as error:
        raise InvalidValueError(
            f"The accepted misses do not read: {error}", file=str(path)
        ) from error
