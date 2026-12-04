"""The verification ledger: each analytic case's measured error or order, kept beside the tests."""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field

LEDGER_SCHEMA: Final = "nanopnp/ledger/v0.8"

DRIFT_TOLERANCE = 0.1

ROUND_OFF = 1e-3

RECORD_COMMAND = "uv run just ledger"

_FITTED = ("VER-03", "VER-99")

CORRECTION_CASES: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = {
    "willems2020_nacl": {
        "diffusivity": _FITTED,
        "mobility": ("VER-04", "VER-05", "VER-99"),
        "viscosity": _FITTED,
        "permittivity": _FITTED,
        "density": _FITTED,
    },
}
"""The analytic cases of each shipped correction model, by property."""

STERIC_CASES: Final[Mapping[str, tuple[str, ...]]] = {"borukhov": ("VER-18",)}
"""The analytic cases of each shipped steric form."""

ESTIMATE_CASES: Final[tuple[str, ...]] = ("VER-100",)
"""The analytic cases of the mesh-error estimate."""


class Measurement(BaseModel):
    """One number a test measured at an analytic case, with the limit the test asserts."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    case: str
    test: str
    quantity: str
    kind: Literal["error", "order"]
    value: float
    limit: float


class LedgerFile(BaseModel):
    """The stored ledger: every measurement, and where and on which tree it was recorded."""

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    schema_: Literal["nanopnp/ledger/v0.8"] = Field(alias="schema")
    environment: str
    commit: str
    measurements: list[Measurement]

    def find(self, test: str, quantity: str) -> Measurement | None:
        """Return the stored measurement of ``quantity`` by ``test``, or None."""
        for measurement in self.measurements:
            if measurement.test == test and measurement.quantity == quantity:
                return measurement
        return None


def read_ledger(path: Path) -> LedgerFile:
    """Read and validate a ledger file."""
    return LedgerFile.model_validate(json.loads(path.read_text(encoding="utf-8")))


def write_ledger(
    path: Path, environment: str, commit: str, measurements: Iterable[Measurement]
) -> None:
    """Write the ledger whole, its measurements sorted so that a diff shows only what moved."""
    ordered = sorted(measurements, key=lambda m: (m.case, m.test, m.quantity))
    document = LedgerFile(
        schema=LEDGER_SCHEMA, environment=environment, commit=commit, measurements=ordered
    ).model_dump(by_alias=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")


def compare(
    stored: LedgerFile, measured: Measurement, *, platform: str = sys.platform
) -> str | None:
    """Return why ``measured`` disagrees with the stored ledger, or None where it agrees.

    A measurement the file lacks, or one whose case, kind or limit moved, fails on every platform.
    The value is compared on Linux alone, within a tenth of the stored one, and not where the
    stored value is under a thousandth of its limit, which is round-off.
    """
    where = f"{measured.test}, {measured.quantity!r}"
    entry = stored.find(measured.test, measured.quantity)
    if entry is None:
        return f"{where}: the ledger holds no such measurement; record it with `{RECORD_COMMAND}`"
    for field in ("case", "kind", "limit"):
        was, now = getattr(entry, field), getattr(measured, field)
        if was != now:
            return (
                f"{where}: the {field} is {now!r}, the ledger's {was!r}; "
                f"record it with `{RECORD_COMMAND}`"
            )
    if not platform.startswith("linux") or abs(entry.value) < ROUND_OFF * abs(entry.limit):
        return None
    if abs(measured.value - entry.value) > DRIFT_TOLERANCE * abs(entry.value):
        return (
            f"{where}: measured {measured.value:.6g}, the ledger {entry.value:.6g} on "
            f"{stored.environment}, beyond a tenth of it; if the change is meant, record it with "
            f"`{RECORD_COMMAND}`"
        )
    return None
