"""The files of the comparison's solves, and the point that each solve gives it."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from nanopnp.core.errors import EXIT_CONVERGENCE, InvalidValueError, listed
from nanopnp_dev.comparison.quantities import values_of
from nanopnp_dev.comparison.sets import Key, Model, Settings, expected

__all__ = ["SHARD_SCHEMA", "Outcome", "Point", "Row", "Shard", "read_shards", "solved"]

SHARD_SCHEMA: Literal["nanopnp/comparison-shard/v0.11"] = "nanopnp/comparison-shard/v0.11"

Outcome = Literal["solved", "refused", "failed"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Point(_Strict):
    """What one solve gives the comparison: its outcome and its compared quantities."""

    model: Model
    settings: Settings = "default"
    concentration_M: float
    bias_V: float
    trans_M: float | None = None
    mesh: int = 0
    outcome: Outcome
    reason: str | None = None
    elements: int | None = None
    values: dict[str, float] = Field(default_factory=dict)

    @property
    def key(self) -> Key:
        """What names the solve."""
        return Key(
            self.model,
            self.settings,
            self.concentration_M,
            self.bias_V,
            self.trans_M,
            self.mesh,
        )


class Row(_Strict):
    """One solve of a shard, as its sweep's row and its manifest record it."""

    model: Model
    settings: Settings
    concentration_M: float
    bias_V: float
    trans_M: float | None
    mesh: int
    status: str
    exit_class: int
    error: str | None
    refusal: dict[str, object] | None
    seconds: float
    iterations: int | None
    warm_start: dict[str, object] | None
    quantities: dict[str, object]
    mesh_hash: str | None = None
    elements: int | None = None
    stabilisation: str | None = None
    deviations: dict[str, object] | None = None

    def point(self) -> Point:
        """Return what the solve gives the comparison.

        A solve is refused where a gate stopped it or it did not converge. Any other end is a
        failure, which says nothing of the point.
        """
        ok = self.status == "ok"
        refused = not ok and (self.refusal is not None or self.exit_class == EXIT_CONVERGENCE)
        return Point(
            model=self.model,
            settings=self.settings,
            concentration_M=self.concentration_M,
            bias_V=self.bias_V,
            trans_M=self.trans_M,
            mesh=self.mesh,
            outcome="solved" if ok else "refused" if refused else "failed",
            reason=None if ok else self._reason(),
            elements=self.elements,
            values=values_of(self.quantities, self.bias_V) if ok else {},
        )

    def _reason(self) -> str:
        if self.refusal is None:
            return self.error or self.status
        found = self.refusal
        where = (
            ""
            if found.get("r_nm") is None
            else f" at r = {found['r_nm']:.4g} nm, z = {found['z_nm']:.4g} nm"
        )
        gate, quantity = str(found["gate"]), str(found["quantity"])
        named = quantity if gate in quantity else f"{gate}: {quantity}"
        # JSON has no number for a value that is not finite, so the shard's file holds none.
        value = "not finite" if found["value"] is None else f"{found['value']:.4g}"
        return f"{named} = {value}{where}"


class Shard(_Strict):
    """A shard's file: where and how its solves ran, and one row for each.

    Parameters
    ----------
    size_scale
        The factor on the default mesh's element sizes; only 1 is compared.
    rtol, element_order
        The solves' own, which a mesh-error ladder's estimate reads.
    """

    schema_id: Literal["nanopnp/comparison-shard/v0.11"] = Field(alias="schema")
    shard: str
    commit: str
    machine: dict[str, object]
    size_scale: float
    rtol: float
    element_order: int
    seconds: float
    rows: tuple[Row, ...]


def read_shards(folder: Path, names: Iterable[str]) -> dict[str, Shard]:
    """Read the files of these shards that a folder holds, in it or in a folder of it.

    Raises
    ------
    InvalidValueError
        If two files hold one shard, or a file is of a trial on a coarser mesh.
    """
    found: dict[str, Shard] = {}
    for name in names:
        paths = sorted(folder.rglob(f"{name}.json"))
        if len(paths) > 1:
            raise InvalidValueError(
                f"The folder holds {len(paths)} files of the shard {name}. Keep the one to judge.",
                file=str(folder),
            )
        if not paths:
            continue
        shard = Shard.model_validate_json(paths[0].read_bytes())
        if shard.shard != name:
            raise InvalidValueError(
                f"The file holds the shard {shard.shard} under the name of {name}.",
                file=str(paths[0]),
            )
        if shard.size_scale != 1.0:
            raise InvalidValueError(
                f"The shard was solved on a mesh {shard.size_scale:g} times as coarse as the "
                "default, which gives no comparison.",
                file=str(paths[0]),
            )
        found[name] = shard
    return found


def solved(name: str, shards: Mapping[str, Shard]) -> tuple[dict[Key, Point], list[str]]:
    """Return a set's points by their keys, and each one that is missing, in words.

    A shard with no file, a solve with no row, and one that failed otherwise than by a refusal
    are missing.
    """
    points: dict[Key, Point] = {}
    missing: list[str] = []
    for shard, keys in expected(name).items():
        if shard not in shards:
            missing.append(f"the file {shard}.json")
            continue
        rows = [row.point() for row in shards[shard].rows]
        held = {point.key: point for point in rows}
        if len(held) != len(rows) or not set(held) <= set(keys):
            strange = [key.words() for key in held if key not in keys] or ["a solve twice"]
            raise InvalidValueError(
                f"The shard {shard} holds what its set does not: {listed(strange)}. Solve it again."
            )
        for key in keys:
            if key not in held:
                missing.append(f"the {key.words()}")
            elif held[key].outcome == "failed":
                missing.append(f"the {key.words()}, which failed: {held[key].reason}")
            else:
                points[key] = held[key]
    return points, missing
