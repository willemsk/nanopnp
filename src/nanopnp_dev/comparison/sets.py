"""The points that the comparison solves, in the shards that one job each takes."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Literal, NamedTuple

from nanopnp_dev.paper import BIASES_V, SALTS_M
from nanopnp_dev.reference_index import Point, point

__all__ = [
    "ABLATIONS",
    "HELD",
    "KNOWN",
    "LADDER_MESHES",
    "LADDER_RATIO",
    "SETS",
    "SHARDS",
    "Key",
    "Model",
    "Run",
    "Settings",
    "expected",
    "millivolts",
]

Model = Literal["full", "classical", "no-concentration", "no-wall", "no-steric"]
Settings = Literal["default", "reference"]

ABLATIONS: tuple[Model, ...] = ("no-concentration", "no-wall", "no-steric")

# The mesh-error ladders' meshes, the default one first, and the ratio of their sizes (section 7.4).
LADDER_MESHES = 3
LADDER_RATIO = 1.25


def millivolts(bias_V: float) -> str:
    """Return a bias in words, in mV and with its sign."""
    return f"{1e3 * bias_V:+g} mV" if bias_V else "0 mV"


class Key(NamedTuple):
    """What names one solve; ``mesh`` counts a ladder's meshes from the default one."""

    model: Model
    settings: Settings
    concentration_M: float
    bias_V: float
    trans_M: float | None = None
    mesh: int = 0

    @property
    def at(self) -> Point:
        """The salt and the bias, as the reference tables are keyed."""
        return point(self.concentration_M, self.bias_V)

    def words(self) -> str:
        """Return the solve's name as a message gives it."""
        beside = "" if self.trans_M is None else f" in cis and {self.trans_M:g} M in trans"
        settings = "" if self.settings == "default" else ", in the reference's settings"
        mesh = "" if self.mesh == 0 else f", on mesh {self.mesh + 1} of its ladder"
        return (
            f"{self.model} model at {self.concentration_M:g} M{beside} and "
            f"{millivolts(self.bias_V)}{settings}{mesh}"
        )


@dataclass(frozen=True)
class Run:
    """One salt of one model, solved along the bias, or on a ladder of meshes at each bias."""

    model: Model
    settings: Settings
    concentration_M: float
    biases_V: tuple[float, ...]
    trans_M: float | None = None
    meshes: int = 1

    @property
    def origin(self) -> int:
        """The index of the bias nearest to zero, which the run starts from."""
        return min(range(len(self.biases_V)), key=lambda index: abs(self.biases_V[index]))

    def key(self, bias_V: float, mesh: int = 0) -> Key:
        """Return the key of one of the run's solves."""
        salt, bias = point(self.concentration_M, bias_V)
        return Key(self.model, self.settings, salt, bias, self.trans_M, mesh)

    def solves(self) -> Iterator[Key]:
        """Yield the key of each of the run's solves."""
        for bias in self.biases_V:
            for mesh in range(self.meshes):
                yield self.key(bias, mesh)


def _volts(*biases_mV: int) -> tuple[float, ...]:
    return tuple(bias / 1000 for bias in sorted(biases_mV))


def _both(*biases_mV: int) -> tuple[float, ...]:
    return _volts(*(-bias for bias in biases_mV), *biases_mV)


_MEASURED = _volts(*range(-150, 151, 5), -200, -175, 175, 200)
_ENDS = _volts(0, *(sign * bias for bias in (50, 100, 125, 150, 175, 200) for sign in (-1, 1)))
_BETWEEN = _volts(-200, -100, 0, 100, 200)
_THREE = _volts(-150, 0, 150)
_SEVEN_M = (0.005, 0.05, 0.15, 0.5, 1.0, 3.0, 5.0)


def _full(biases_V: tuple[float, ...], *salts_M: float) -> tuple[Run, ...]:
    return tuple(Run("full", "default", salt, biases_V) for salt in salts_M)


def _reference(*salts_M: float) -> tuple[Run, ...]:
    return tuple(Run("full", "reference", salt, _THREE) for salt in salts_M)


def _ladder(salt_M: float) -> tuple[Run, ...]:
    return (Run("full", "default", salt_M, _volts(0, 150), meshes=LADDER_MESHES),)


def _classical(*salts_M: float) -> tuple[Run, ...]:
    biases = _both(50, 100, 150, 200)
    return tuple(Run("classical", "default", salt, biases) for salt in salts_M)


def _ablation(model: Model) -> tuple[Run, ...]:
    return tuple(Run(model, "default", salt, _both(150)) for salt in _SEVEN_M)


SHARDS: Mapping[str, tuple[Run, ...]] = {
    "marks-default": _full(_THREE, 0.005, 0.05, 0.5, 3.0, 5.0),
    "marks-reference-low": _reference(0.005, 0.05, 0.5),
    "marks-reference-high": _reference(3.0, 5.0),
    "marks-mesh-0.05": _ladder(0.05),
    "marks-mesh-3": _ladder(3.0),
    "nightly": _full(_THREE, 0.15, 1.0),
    "full-0.05": _full(_MEASURED, 0.05),
    "full-0.15": _full(_MEASURED, 0.15),
    "full-0.5": _full(_MEASURED, 0.5),
    "full-1": _full(_MEASURED, 1.0),
    "full-3": _full(_MEASURED, 3.0),
    "full-0.005": (
        *_full(_ENDS, 0.005),
        Run("full", "default", 1.0, (0.0,), trans_M=0.15),
    ),
    # A refused solve gives its neighbour no start, so each bias of a salt that is refused climbs
    # the whole continuation ladder, and such a salt shares no job with the ones that solve.
    "full-5": _full(_ENDS, 5.0),
    "full-between-low": _full(_BETWEEN, 0.01, 0.025, 0.075, 0.1, 0.125, 0.2, 0.25),
    "full-between-high": _full(_BETWEEN, 0.3, 0.4, 0.75, 1.5, 2.0, 2.5, 4.0),
    "classical-low": _classical(*_SEVEN_M[:5]),
    "classical-high": _classical(*_SEVEN_M[5:]),
    "no-concentration": _ablation("no-concentration"),
    "no-wall": _ablation("no-wall"),
    "no-steric": _ablation("no-steric"),
}
"""Each job's runs."""

SETS: Mapping[str, tuple[str, ...]] = {
    "marks": tuple(name for name in SHARDS if name.startswith("marks-")),
    "nightly": ("nightly",),
    "full": tuple(name for name in SHARDS if name != "nightly" and not name.startswith("marks-")),
}
"""Each set's shards, by the name that a dispatch of the workflow gives it."""

KNOWN: frozenset[Point] = frozenset(point(salt, bias) for salt in SALTS_M for bias in BIASES_V)
"""The points compared with the paper before the marks were set, which decide nothing."""


def _held(item: str, model: Model, biases_V: tuple[float, ...], *salts_M: float) -> dict[Key, str]:
    runs = (Run(model, "default", salt, biases_V) for salt in salts_M)
    return {key: item for run in runs for key in run.solves()}


HELD: Mapping[Key, str] = {
    **_held("REV-12.03-2", "full", _volts(-100, 0, 100, 200), 4.0),
    **_held("REV-12.03-2", "full", _ENDS, 5.0),
    **_held("REV-12.03-3", "classical", _volts(-50, 50, 100, 150, 200), 0.5),
    **_held("REV-12.03-3", "classical", _both(50, 100, 150, 200), 1.0, 3.0, 5.0),
}
"""Each refused solve that a review item holds, with the item's name."""


def expected(name: str) -> dict[str, tuple[Key, ...]]:
    """Return the solves of each shard of a set."""
    return {
        shard: tuple(key for run in SHARDS[shard] for key in run.solves()) for shard in SETS[name]
    }
