"""The nanopnp/sweep/v0.5 specification document (FR-24, IF-03, §5.3.4)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, ValidationError, model_validator

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, RuledValueError, listed
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.case import CaseValidationError, FieldValue, render_problems
from nanopnp.io.models import read_case_file
from nanopnp.sweep.generate import Recipe, Sample, sampled, steps

__all__ = [
    "SCHEMA",
    "Axis",
    "SweepDocument",
    "load_sweep",
    "loads_sweep",
]

SCHEMA: str = SWEEP_SCHEMA

Assignment = Mapping[str, FieldValue]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Axis(_Strict):
    """One axis of the sweep grid: an ordered list of assignments.

    Its values are written in one form: ``assignments``, ``sample``, a seeded sample of points,
    or ``path`` with ``values`` or with ``generate``, the recipe that makes them.

    Parameters
    ----------
    name
        Used in diagnostics and the plan file.
    origin
        Index of the point the warm-start forest is rooted at. Where a recipe's axis declares
        none, it is the value of least magnitude, the positive one of a tie.
    """

    name: str
    assignments: list[dict[str, FieldValue]] | None = None
    path: str | None = None
    values: list[FieldValue] | None = None
    generate: Recipe | None = None
    sample: Sample | None = None
    origin: int = 0
    _points: tuple[Assignment, ...] = PrivateAttr(default=())

    @model_validator(mode="after")
    def _one_form_and_a_real_origin(self) -> Axis:
        self._check_form()
        self._points = self._expanded()
        if not self._points:
            raise ValueError(f"The axis {self.name!r} declares no values, so it varies nothing.")
        if self.generate is not None and "origin" not in self.model_fields_set:
            # Past the model's own setattr, which would mark the origin as declared.
            self.__dict__["origin"] = _easiest(self._points, str(self.path))
        if not 0 <= self.origin < len(self._points):
            raise ValueError(
                f"The axis {self.name!r} declares the origin {self.origin}, which is not an "
                f"index into its {len(self._points)} values (0 to {len(self._points) - 1})."
            )
        return self

    def _check_form(self) -> None:
        forms = {
            "assignments:": self.assignments,
            "values:": self.values,
            "generate:": self.generate,
            "sample:": self.sample,
        }
        written = [key for key, form in forms.items() if form is not None]
        if len(written) != 1:
            raise ValueError(
                f"The axis {self.name!r} is written in one form: assignments: (a list of "
                "path-to-value mappings), or path: with values: (one path, several values) or "
                "with generate: (one path, a recipe of its values), or sample: (a seeded random "
                "sample). This one gives " + (listed(written) if written else "none of them") + "."
            )
        single = self.values is not None or self.generate is not None
        if single and self.path is None:
            raise ValueError(
                f"The axis {self.name!r} gives {written[0]} without path:. The single-path form "
                "needs both."
            )
        if not single and self.path is not None:
            raise ValueError(
                f"The axis {self.name!r} gives path: beside {written[0]}, which names its own "
                "paths. Leave path: out."
            )
        if self.sample is not None and "origin" in self.model_fields_set:
            raise RuledValueError(
                f"The axis {self.name!r} is a random sample, whose points each start from "
                "scratch, so it has no origin. Leave origin: out.",
                rule=("FR-24", "NUM-18"),
            )

    def _expanded(self) -> tuple[Assignment, ...]:
        if self.assignments is not None:
            return tuple(dict(entry) for entry in self.assignments)
        path = str(self.path)
        if self.generate is not None or self.sample is not None:
            try:
                if self.sample is not None:
                    return sampled(self.sample)
                if self.generate is not None:
                    return tuple({path: value} for value in steps(self.generate))
            except ValueError as error:
                raise RuledValueError(f"The axis {self.name!r} {error}", rule=("FR-24",)) from None
        return tuple({path: value} for value in self.values or ())

    def points(self) -> tuple[Assignment, ...]:
        """Return this axis's assignments, whatever form it is written in."""
        return self._points

    def written(self) -> dict[str, FieldValue]:
        """Return this axis as a sweep file writes it.

        ``origin`` is there only where it was declared, 0 included for a recipe, and never as
        worked out, so that a later change of the recipe moves the default with it.
        """
        drawn: dict[str, FieldValue] = {
            "name": self.name,
            **self.model_dump(
                include={"assignments", "path", "values", "generate", "sample"},
                exclude_defaults=True,
            ),
        }
        if "origin" in self.model_fields_set and (self.origin != 0 or self.generate is not None):
            drawn["origin"] = self.origin
        return drawn

    def paths(self) -> tuple[str, ...]:
        """Return every case-file path this axis writes, in first-seen order."""
        seen: dict[str, None] = {}
        for assignment in self.points():
            for path in assignment:
                seen.setdefault(path, None)
        return tuple(seen)

    def summary(self) -> dict[str, object]:
        """Return the record the plan file carries of this axis."""
        record: dict[str, object] = {
            "name": self.name,
            "paths": list(self.paths()),
            "length": len(self.points()),
            "origin": self.origin,
        }
        # Only where written, so a plan of a file without either keeps its hash.
        if self.generate is not None:
            record["generate"] = self.generate.model_dump()
        if self.sample is not None:
            record["sample"] = self.sample.summary()
        return record


def _easiest(points: Sequence[Assignment], path: str) -> int:
    # The point nearest 0, where a solve is easiest, the positive one of a tie.
    values = [float(point[path]) for point in points]
    return min(range(len(values)), key=lambda index: (abs(values[index]), values[index] < 0.0))


class SweepDocument(_Strict):
    """A validated sweep specification."""

    schema_id: str = Field(alias="schema")
    name: str
    base: Path
    axes: list[Axis] = Field(default_factory=list)
    workers: int | None = Field(default=None, ge=1)

    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="after")
    def _names_are_distinct(self) -> SweepDocument:
        names = [axis.name for axis in self.axes]
        duplicates = sorted({name for name in names if names.count(name) > 1})
        if duplicates:
            raise ValueError(
                f"The axis names {', '.join(repr(n) for n in duplicates)} appear more than "
                "once. Give each axis a name of its own."
            )
        return self

    def base_path(self, source: Path | None) -> Path:
        """Return the base case's path, resolved against the sweep document's directory."""
        if self.base.is_absolute() or source is None:
            return self.base
        return (source.parent / self.base).resolve()

    def shape(self) -> tuple[int, ...]:
        """Return the length of each axis, in declaration order."""
        return tuple(len(axis.points()) for axis in self.axes)

    def origins(self) -> tuple[int, ...]:
        """Return each axis's declared origin index, in declaration order."""
        return tuple(axis.origin for axis in self.axes)

    def summary(self) -> dict[str, object]:
        """Return the record the plan file carries of what was asked for."""
        return {
            "schema": self.schema_id,
            "name": self.name,
            "base": str(self.base),
            "axes": [axis.summary() for axis in self.axes],
        }


def loads_sweep(text: str, *, source: str = "<string>") -> SweepDocument:
    """Validate a sweep document from YAML text.

    Parameters
    ----------
    source
        Name used in diagnostics.
    """
    try:
        parsed = load_yaml(text)
    except yaml.YAMLError as error:
        raise CaseValidationError(f"{source} is not valid YAML: {error}") from None
    if not isinstance(parsed, dict):
        found = type(parsed).__name__
        raise CaseValidationError(
            f"{source} holds a {found} at the top level, not a sweep document."
        )
    _check_schema(parsed, source)
    try:
        return SweepDocument.model_validate(parsed)
    except ValidationError as error:
        raise CaseValidationError(render_problems(source, error), error) from None


def _check_schema(parsed: Mapping[str, object], source: str) -> None:
    declared = parsed.get("schema")
    if declared != SCHEMA:
        raise CaseValidationError(
            f"{source} declares the schema {declared!r}. This build reads {SCHEMA!r}."
        )


def load_sweep(path: str | Path) -> SweepDocument:
    """Read and validate a sweep document from path."""
    source = Path(path)
    return loads_sweep(read_case_file(source), source=str(source))


def merged(assignments: Sequence[Assignment], axes: Sequence[Axis]) -> dict[str, FieldValue]:
    """Return one point's assignments, merged across the axes; refuse a path two axes write."""
    merged_assignment: dict[str, FieldValue] = {}
    owner: dict[str, str] = {}
    for axis, assignment in zip(axes, assignments, strict=True):
        for path, value in assignment.items():
            if path in owner:
                raise InvalidValueError(
                    f"The axes {owner[path]!r} and {axis.name!r} both write {path!r}. One "
                    "overwrites the other in silence, and the dataset reports an axis the "
                    "members never varied. Give each path to one axis.",
                    case_paths=(path,),
                )
            owner[path] = axis.name
            merged_assignment[path] = value
    return merged_assignment
