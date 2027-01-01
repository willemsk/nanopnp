"""The marks: how close a result must come to the paper's, from the project's own runs alone."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import ComputedValueError, InvalidValueError, MissingFileError, listed
from nanopnp.core.paths import VALIDATION_DIR
from nanopnp.io.store import atomic_write_bytes
from nanopnp.post.mesh_error import FLOOR_TIMES_RTOL, estimate
from nanopnp.post.qoi import rectification_ratio
from nanopnp_dev.comparison.cases import Pore
from nanopnp_dev.comparison.quantities import (
    AVERAGES,
    FLOWS,
    MARK_OF,
    POTENTIALS,
    RECTIFICATION,
    RULES,
    Rule,
)
from nanopnp_dev.comparison.sets import LADDER_MESHES, Key
from nanopnp_dev.comparison.shapes import Point, Shard, solved

__all__ = [
    "LEAST_POINTS",
    "MARKS_SCHEMA",
    "Floor",
    "Mark",
    "Marks",
    "from_shards",
    "make",
    "marks_file",
    "read_marks",
    "write_marks",
]

MARKS_SCHEMA: Literal["nanopnp/comparison-marks/v0.11"] = "nanopnp/comparison-marks/v0.11"

# Below this many points that both settings solve, the fixed marks hold (section 7.4's NOTE).
LEAST_POINTS = 8

# The share of its scale from which a value with a floor is read relatively (section 7.4's NOTE).
_SHARE = 0.2

# The published tables hold full digits, so that their rounding adds nothing.
_ROUNDING = 0.0


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


class Floor(_Strict):
    """The least difference that passes, in the quantity's unit, and what it is made of."""

    share: float = Field(description="The current's mark times the quantity's scale.")
    difference: float = Field(description="The largest difference where the value is small.")
    bar: float = Field(description="The larger mesh-error bar where the value is small.")
    ceiling: float
    floor: float


class Mark(_Strict):
    """A quantity's mark and its parts; each part is relative, or absolute for the transport number.

    Parameters
    ----------
    compared
        How many differences the largest was taken over.
    bar_times
        How often the bar counts in the sum.
    """

    kind: Literal["relative", "absolute", "floored"]
    compared: int
    difference: float
    bar: float
    bar_times: int
    rounding: float
    versions: float
    continuity: float
    sum: float
    ceiling: float
    mark: float
    floor: Floor | None = None

    def allowed(self, published: float) -> float:
        """Return the largest difference that passes at a published value.

        It is relative to that value, or in the quantity's unit for the transport number and a
        quantity with a floor.
        """
        if self.floor is None:
            return self.mark
        return max(self.mark * abs(published), self.floor.floor)


class Marks(_Strict):
    """The committed marks, with the points that they were made from.

    Parameters
    ----------
    commits
        The commit that each shard was solved on.
    both
        How many points both settings solved.
    fixed
        Whether the fixed marks hold, because too few were.
    """

    schema_id: Literal["nanopnp/comparison-marks/v0.11"] = Field(alias="schema")
    pore: str
    commits: dict[str, str]
    rtol: float
    element_order: int
    both: int
    fixed: bool
    marks: dict[str, Mark]
    points: tuple[Point, ...]


@dataclass
class _Found:
    """The differences or the bars of one mark, relative and below a fifth of the scale."""

    relative: list[float] = field(default_factory=list)
    small: list[float] = field(default_factory=list)

    def add(self, rule: Rule, amount: float, value: float) -> None:
        if rule.kind == "absolute":
            self.relative.append(amount)
        elif rule.kind == "floored" and abs(value) < _SHARE * rule.scale:
            self.small.append(amount)
        else:
            self.relative.append(amount / abs(value))


def _value(point: Point, name: str) -> float:
    if name not in point.values:
        raise ComputedValueError(f"The {point.key.words()} gives no {name}. Solve it again.")
    return point.values[name]


def _compared(bias_V: float) -> tuple[str, ...]:
    # The conductance is the current over the bias, and takes the current's mark.
    if bias_V == 0.0:
        return (*AVERAGES, *POTENTIALS)
    return (*(name for name in FLOWS if MARK_OF[name] == name), *AVERAGES)


def _ratio(points: Mapping[Key, Point], key: Key) -> float | None:
    found = [points[key._replace(bias_V=bias)] for bias in (key.bias_V, -key.bias_V)]
    if any(point.outcome != "solved" for point in found):
        return None
    return rectification_ratio(*(_value(point, "current_A") for point in found))


def _differences(points: Mapping[Key, Point]) -> tuple[dict[str, _Found], int]:
    found = {name: _Found() for name in RULES}
    both = 0
    for key, ours in points.items():
        if (
            key.mesh
            or key.settings != "default"
            or key._replace(settings="reference") not in points
        ):
            continue
        other = key._replace(settings="reference")
        theirs = points[other]
        if key.bias_V > 0.0:
            ratios = (_ratio(points, key), _ratio(points, other))
            if ratios[0] is not None and ratios[1] is not None:
                found[RECTIFICATION].add(
                    RULES[RECTIFICATION], abs(ratios[1] - ratios[0]), ratios[0]
                )
        if not ours.outcome == theirs.outcome == "solved":
            continue
        both += 1
        for name in _compared(key.bias_V):
            value, mark = _value(ours, name), MARK_OF[name]
            found[mark].add(RULES[mark], abs(_value(theirs, name) - value), value)
    return found, both


def _bars(points: Mapping[Key, Point], rtol: float, element_order: int) -> dict[str, _Found]:
    found = {name: _Found() for name in RULES}
    bases = {key._replace(mesh=0) for key in points if key.mesh}
    for zero in (False, True):
        standing = 0
        for base in sorted(key for key in bases if (key.bias_V == 0.0) == zero):
            ladder = [points[base._replace(mesh=mesh)] for mesh in range(LADDER_MESHES)]
            if any(point.outcome != "solved" for point in ladder):
                continue
            standing += 1
            for name in POTENTIALS if zero else _compared(base.bias_V):
                bar = estimate(
                    [_value(point, name) for point in ladder],
                    [point.elements or 0 for point in ladder],
                    floor=FLOOR_TIMES_RTOL * rtol,
                    element_order=element_order,
                )
                found[MARK_OF[name]].add(RULES[MARK_OF[name]], bar.bar, bar.value)
        if not standing:
            raise ComputedValueError(
                f"No ladder of meshes {'at 0 mV' if zero else 'off 0 mV'} was solved whole, so the "
                "mesh's own error is not known. The marks need a decision by the author."
            )
    # A ratio of two currents takes the current's bar, which its rule counts twice.
    found[RECTIFICATION] = found["current_A"]
    return found


def make(
    points: Mapping[Key, Point], *, rtol: float, element_order: int
) -> tuple[dict[str, Mark], int]:
    """Return each quantity's mark, and at how many points both settings were solved.

    Parameters
    ----------
    points
        The solves of the set ``marks``, each solved or refused.
    rtol, element_order
        The solves' own, as the mesh-error estimate reads them.

    Raises
    ------
    ComputedValueError
        If a solve gives no value of a quantity, or no ladder of meshes was solved whole.
    """
    differences, both = _differences(points)
    bars = _bars(points, rtol, element_order)
    fixed = both < LEAST_POINTS
    marks: dict[str, Mark] = {}
    for name, rule in RULES.items():
        difference = max(differences[name].relative, default=0.0)
        bar = max(bars[name].relative, default=0.0)
        total = difference + rule.bar_times * bar + _ROUNDING + rule.versions + rule.continuity
        floor = None
        if rule.kind == "floored":
            share = marks["current_A"].mark * rule.scale
            small = max(differences[name].small, default=0.0)
            small_bar = max(bars[name].small, default=0.0)
            floor = Floor(
                share=share,
                difference=small,
                bar=small_bar,
                ceiling=rule.floor_ceiling,
                floor=rule.floor_ceiling
                if fixed
                else min(max(share, small + small_bar), rule.floor_ceiling),
            )
        marks[name] = Mark(
            kind=rule.kind,
            compared=len(differences[name].relative) + len(differences[name].small),
            difference=difference,
            bar=bar,
            bar_times=rule.bar_times,
            rounding=_ROUNDING,
            versions=rule.versions,
            continuity=rule.continuity,
            sum=total,
            ceiling=rule.ceiling,
            mark=rule.ceiling if fixed else min(total, rule.ceiling),
            floor=floor,
        )
    return marks, both


def _one(name: str, found: Sequence[float]) -> float:
    if len(set(found)) != 1:
        raise InvalidValueError(
            f"The shards were solved with {name} of {listed(sorted(set(found)))}."
        )
    return found[0]


def from_shards(shards: Mapping[str, Shard], pore: Pore) -> Marks:
    """Return the marks of the set ``marks``.

    Raises
    ------
    MissingFileError
        If a shard has no file, or a solve no row or an end that is no refusal. A solve that was
        cancelled says nothing of its point, so nothing stands in for it.
    """
    points, missing = solved("marks", shards)
    if missing:
        raise MissingFileError(
            f"The marks were not made, because these are missing: {listed(missing)}. "
            "Solve their shards again."
        )
    rtol = _one("tolerances", [shard.rtol for shard in shards.values()])
    order = int(_one("element orders", [shard.element_order for shard in shards.values()]))
    marks, both = make(points, rtol=rtol, element_order=order)
    return Marks(
        schema=MARKS_SCHEMA,
        pore=pore.name,
        commits={name: shard.commit for name, shard in shards.items()},
        rtol=rtol,
        element_order=order,
        both=both,
        fixed=both < LEAST_POINTS,
        marks=marks,
        points=tuple(points[key] for key in points),
    )


def marks_file(pore: Pore) -> Path:
    """Return the path of a pore's committed marks."""
    return VALIDATION_DIR / f"{pore.name}-marks.yaml"


def write_marks(marks: Marks, path: Path) -> Path:
    """Write the marks to a file; return its path."""
    document = marks.model_dump(mode="json", by_alias=True, exclude_none=True)
    text = yaml.safe_dump(document, sort_keys=False, width=100)
    path.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(path, text.encode("utf-8"))
    return path


def read_marks(path: Path) -> Marks:
    """Read the committed marks.

    Raises
    ------
    MissingFileError
        If there are none: nothing is compared before they are committed.
    InvalidValueError
        If the file does not read.
    """
    if not path.is_file():
        raise MissingFileError(
            f"{path} is absent. Make and commit the marks before anything is compared."
        )
    try:
        return Marks.model_validate(load_yaml(path.read_text(encoding="utf-8")))
    except ValidationError as error:
        raise InvalidValueError(f"The marks do not read: {error}", file=str(path)) from error
