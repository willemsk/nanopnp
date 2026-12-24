"""The nanopnp/sweep/v0.5 specification document (FR-24, IF-03, §5.3.4)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    PrivateAttr,
    ValidationError,
    ValidationInfo,
    model_validator,
)

from nanopnp.core.documents import load_yaml
from nanopnp.core.errors import InvalidValueError, RuledValueError, listed
from nanopnp.io.artefact import SWEEP_SCHEMA
from nanopnp.io.case import CaseValidationError, FieldValue, render_problems
from nanopnp.io.models import read_case_file
from nanopnp.sweep.generate import (
    Recipe,
    Sample,
    named_unit,
    points_from_csv,
    sampled,
    steps,
)

__all__ = [
    "SCHEMA",
    "Axis",
    "SweepDocument",
    "linked_axes",
    "linked_files",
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
    ``csv``, a file of points beside the sweep file, or ``path`` with ``values`` or with
    ``generate``, the recipe that makes them.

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
    csv: str | None = None
    origin: int = 0
    _points: tuple[Assignment, ...] = PrivateAttr(default=())
    _csv_digest: str | None = PrivateAttr(default=None)

    @model_validator(mode="after")
    def _one_form_and_a_real_origin(self, info: ValidationInfo) -> Axis:
        self._check_form()
        given: Mapping[str, object] = info.context or {}
        if self.csv is not None:
            if not given.get("read_linked", True):
                return self
            self._read_csv(self.csv, cast("Path | None", given.get("beside")))
        else:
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
            "csv:": self.csv,
        }
        written = [key for key, form in forms.items() if form is not None]
        if len(written) != 1:
            raise RuledValueError(
                f"The axis {self.name!r} is written in one form: assignments: (a list of "
                "path-to-value mappings), or path: with values: (one path, several values) or "
                "with generate: (one path, a recipe of its values), or sample: (a seeded random "
                "sample), or csv: (a file of points). This one gives "
                + (listed(written) if written else "none of them")
                + ".",
                rule=("FR-24",),
            )
        single = self.values is not None or self.generate is not None
        if single and self.path is None:
            raise RuledValueError(
                f"The axis {self.name!r} gives {written[0]} without path:. The single-path form "
                "needs both.",
                rule=("FR-24",),
            )
        if not single and self.path is not None:
            raise RuledValueError(
                f"The axis {self.name!r} gives path: beside {written[0]}, which names its own "
                "paths. Leave path: out.",
                rule=("FR-24",),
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
                    made = steps(self.generate, named_unit(path))
                    return tuple({path: value} for value in made)
            except RuledValueError as error:
                raise RuledValueError(
                    f"The axis {self.name!r} gives no points. {error}", rule=error.rule
                ) from None
        return tuple({path: value} for value in self.values or ())

    def _read_csv(self, name: str, beside: Path | None) -> None:
        if beside is None and not Path(name).is_absolute():
            raise RuledValueError(
                f"The axis {self.name!r} names the CSV {name} beside its sweep file, and this "
                "sweep was read from text that has no folder. Give the CSV's absolute path.",
                rule=("FR-24",),
            )
        try:
            points, digest = points_from_csv((beside or Path()) / name)
        except RuledValueError as error:
            raise RuledValueError(f"The axis {self.name!r}: {error}", rule=error.rule) from None
        # The project finds a sweep's models in the file as written, so it would miss these.
        models = [path for path in points[0] if path.startswith("models.")]
        if models:
            raise RuledValueError(
                f"The axis {self.name!r} names the CSV {name}, whose column {models[0]} chooses a "
                "model. A linked CSV holds no models. List its rows under assignments: instead.",
                rule=("FR-39",),
            )
        self._points, self._csv_digest = points, digest

    @property
    def unread(self) -> bool:
        """Whether this axis names a CSV that was not read, so it holds no points."""
        return self.csv is not None and self._csv_digest is None

    def check_read(self) -> None:
        """Refuse an axis whose CSV was not read."""
        if self.unread:
            raise InvalidValueError(
                f"The points of the axis {self.name!r} are in the CSV {self.csv}, which was not "
                "read. Read the sweep file with its CSV first.",
                rule=("FR-24",),
            )

    def imported(self) -> Axis:
        """Return this axis with the rows of its CSV written out, or itself where it names none.

        Raises
        ------
        InvalidValueError
            If the CSV was not read.
        """
        if self.csv is None:
            return self
        self.check_read()
        declared = {"origin": self.origin} if "origin" in self.model_fields_set else {}
        rows = [dict(each) for each in self._points]
        return Axis.model_validate({"name": self.name, "assignments": rows, **declared})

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
                include={"assignments", "path", "values", "generate", "sample", "csv"},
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
        # Only where written, so a plan of a file without one keeps its hash.
        if self.generate is not None:
            record["generate"] = self.generate.model_dump()
        if self.sample is not None:
            record["sample"] = self.sample.summary()
        if self.csv is not None:
            record["csv"] = {"file": self.csv, "sha256": self._csv_digest}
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

    def imported(self) -> SweepDocument:
        """Return this document with the rows of every CSV written out as assignments.

        Raises
        ------
        InvalidValueError
            If a CSV was not read.
        """
        return self.model_copy(update={"axes": [axis.imported() for axis in self.axes]})

    def written(self) -> dict[str, FieldValue]:
        """Return this document as a sweep file writes it."""
        drawn: dict[str, FieldValue] = {
            "schema": self.schema_id,
            "name": self.name,
            "base": self.base.as_posix(),
            "axes": [axis.written() for axis in self.axes],
        }
        if self.workers is not None:
            drawn["workers"] = self.workers
        return drawn

    def summary(self) -> dict[str, object]:
        """Return the record the plan file carries of what was asked for."""
        return {
            "schema": self.schema_id,
            "name": self.name,
            "base": str(self.base),
            "axes": [axis.summary() for axis in self.axes],
        }


def loads_sweep(
    text: str,
    *,
    source: str = "<string>",
    beside: Path | None = None,
    read_linked: bool = True,
) -> SweepDocument:
    """Validate a sweep document from YAML text.

    Parameters
    ----------
    source
        Name used in diagnostics.
    beside
        The folder that a CSV named by an axis is read beside.
    read_linked
        Whether to read each CSV. An axis whose CSV is not read holds no points
        (:attr:`Axis.unread`), and the document is refused a plan.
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
        return SweepDocument.model_validate(
            parsed, context={"beside": beside, "read_linked": read_linked}
        )
    except ValidationError as error:
        raise CaseValidationError(render_problems(source, error), error) from None


def _check_schema(parsed: Mapping[str, object], source: str) -> None:
    declared = parsed.get("schema")
    if declared != SCHEMA:
        raise CaseValidationError(
            f"{source} declares the schema {declared!r}. This build reads {SCHEMA!r}."
        )


def load_sweep(path: str | Path, *, read_linked: bool = True) -> SweepDocument:
    """Read and validate a sweep document from path; ``read_linked`` as :func:`loads_sweep` says."""
    source = Path(path)
    return loads_sweep(
        read_case_file(source), source=str(source), beside=source.parent, read_linked=read_linked
    )


def linked_files(path: str | Path) -> tuple[Path, ...]:
    """Return the CSVs a sweep file names, there or not.

    They are read from the file as written, so a mistake elsewhere in it hides none.
    """
    source = Path(path)
    try:
        body = load_yaml(read_case_file(source))
    except (CaseValidationError, OSError, yaml.YAMLError):
        return ()
    named = (source.parent / axis["csv"] for axis in linked_axes(body))
    return tuple(dict.fromkeys(each.resolve() for each in named))


def linked_axes(body: object) -> tuple[dict[str, Any], ...]:
    """Return the axes that name a CSV in a sweep file's body as written, valid or not."""
    axes = body.get("axes") if isinstance(body, dict) else None
    return tuple(
        axis
        for axis in (axes if isinstance(axes, list) else ())
        if isinstance(axis, dict) and isinstance(axis.get("csv"), str) and axis["csv"]
    )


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
