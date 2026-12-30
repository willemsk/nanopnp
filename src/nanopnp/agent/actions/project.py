"""The actions whose answers the project commands print: list, read, forecast, compare and set."""

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING, Any, Literal

from pydantic import Field, JsonValue

from nanopnp.agent.actions.base import Action, Answer, Arguments, held_folder, own_value, within
from nanopnp.api import results
from nanopnp.api.project import (
    MODEL_KINDS,
    Change,
    ProjectError,
    owner_of,
    project_lock,
    split_reference,
)
from nanopnp.api.project.studies import described
from nanopnp.api.results import RunData
from nanopnp.core.errors import InvalidValueError, NanopnpError, listed, worded

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from pathlib import Path

    from nanopnp.api.project import ItemKind, Project
    from nanopnp.api.project.runs import Staleness
    from nanopnp.core.hashing import Canonicalisable

CONTINUATION = "numerics.continuation"
"""What the library sets in a study with a physics model that admits no ladder."""

VARIABLES = "variables."
"""What the path of a study's variable starts with."""

ITEM = "The item, as study/<name>, or <kind>/<name> of a model, as list_project gives it."

STUDY = "The study's name."

RUN = "The run's folder in the project, as list_project gives it."


def held(project: Project, kind: ItemKind, name: str) -> str:
    """Return the name of an item that the project holds.

    Raises
    ------
    ProjectError
        If it holds no such item; the refusal names those it holds.
    """
    names = project.items(kind)
    if name not in names:
        noun = "study" if kind == "study" else f"{kind} model"
        others = f"It holds {listed(names)}." if names else "It holds none."
        raise ProjectError(f"The project holds no {noun} {name}. {others}")
    return name


def held_study(project: Project, given: str) -> str:
    """Return the name of a study that the project holds, given as its name or ``study/<name>``."""
    # A list of the project prints a study as study/<name>, and no item's name holds a slash.
    return held(project, "study", given.removeprefix("study/"))


def _list_project(project: Project, _: Arguments) -> Answer:
    models = {kind: list(project.items(kind)) for kind in MODEL_KINDS}
    try:
        readers = project.models.studies_by_model()
    except NanopnpError:
        # One file that does not read, which the problems name, hides no other item.
        readers = None
    runs = {study: project.runs.newest_first(study) for study in project.items("study")}
    found: dict[Path, Staleness | None] = dict(
        project.runs.each_staleness(run for each in runs.values() for run in each)
    )
    studies: list[Canonicalisable] = []
    for study, own in runs.items():
        reads = (
            None
            if readers is None
            else [f"{kind}/{name}" for (kind, name), users in readers.items() if study in users]
        )
        shown: list[Canonicalisable] = []
        for run in own:
            state, staleness = project.runs.state(run), found[run]
            stale = None if staleness is None else staleness.stale
            shown.append({"run": within(project, run), "state": state, "stale": stale})
        sweeps = [within(project, sweep) for sweep in project.runs.sweeps(study)]
        studies.append({"name": study, "models": reads, "runs": shown, "sweeps": sweeps})
    return Answer(
        {
            "project": str(project.root),
            "name": project.name,
            "models": models,
            "studies": studies,
            "problems": [problem.summary() for problem in project.problems()],
        }
    )


class ReadItem(Arguments):
    """What ``read_item`` takes."""

    item: str = Field(description=ITEM)
    path: str | None = Field(
        default=None,
        description="A path in the case file, such as boundary_conditions.bias_V, or "
        "variables.<name>. Without one, every value is given.",
    )


def _read_item(project: Project, given: ReadItem) -> Answer:
    kind, name = split_reference(given.item)
    held(project, kind, name)
    head = {"project": str(project.root), "item": given.item}
    if kind == "study":
        return Answer({**head, **_study_values(project, name, given.path)})
    changes = _model_changes(project, kind, name, given.path)
    return Answer({**head, "changes": [change.summary() for change in changes]})


def _study_values(project: Project, name: str, path: str | None) -> dict[str, Canonicalisable]:
    reads_variables = path is None or path.startswith(VARIABLES)
    defined = project.studies.case(name).variables if reads_variables else {}
    values: list[dict[str, Canonicalisable]] = []
    if path is not None and path.startswith(VARIABLES):
        variable = path.removeprefix(VARIABLES)
        if variable not in defined:
            raise ProjectError(
                f"The study {name} defines no variable {variable}. It defines {listed(defined)}."
            )
        defined = {variable: defined[variable]}
    else:
        values = [
            {**dataclasses.asdict(value), "value": value.value}
            for value in project.studies.values(name)
            if path in (None, value.path)
        ]
        if path is not None and not values:
            read, owner = project.value("study", name, path), owner_of(path)
            unit, low, high = described(path)
            values = [
                {
                    "kind": owner,
                    "name": path,
                    "path": path,
                    "unit": unit,
                    "low": low,
                    "high": high,
                    "model": None if owner == "study" else read,
                    "study": None,
                    "own": False,
                    "value": read,
                }
            ]
    return {
        "values": values,
        "variables": {each: dict(written) for each, written in defined.items()},
    }


def _model_changes(
    project: Project, kind: ItemKind, name: str, path: str | None
) -> tuple[Change, ...]:
    changes = tuple(each for each in project.changes(kind, name) if path in (None, each.path))
    if path is not None and not changes:
        read = project.value(kind, name, path)
        return (Change(path, "value", owner_of(path), read, None),)
    return changes


class ForecastStudy(Arguments):
    """What ``forecast_study`` takes."""

    study: str = Field(description=STUDY)
    what: Literal["study", "sweep", "mesh-check"] = Field(
        default="study",
        description="study for one run of it, sweep for its sweep file's points too, or "
        "mesh-check for the study on three finer meshes too.",
    )


def _forecast_study(project: Project, given: ForecastStudy) -> Answer:
    studies, name = project.studies, held_study(project, given.study)
    found = studies.preflight(name)
    payload: dict[str, Canonicalisable] = {
        "project": str(project.root),
        "study": name,
        "builds": list(found.builds),
        "reuses": list(found.reuses),
        "timed": None
        if found.timed is None
        else {"seconds": found.timed[0], "run": within(project, found.timed[1])},
        "own": list(found.own),
        "outputs": list(found.outputs),
    }
    if given.what == "study":
        return Answer(payload)
    planned = studies.plan_sweep(name) if given.what == "sweep" else studies.plan_mesh_check(name)
    rebuilds = planned.forecast()
    # The finer meshes of a mesh check take longer than any run on record.
    estimate = studies.sweep_estimate(name, planned) if given.what == "sweep" else None
    payload |= {
        "points": len(planned.plan.points),
        "forecast": rebuilds.summary(),
        "estimate": None if estimate is None else dataclasses.asdict(estimate),
    }
    return Answer(payload, detail=(rebuilds, estimate))


class CompareRuns(Arguments):
    """What ``compare_runs`` takes."""

    first: str = Field(description=RUN)
    second: str = Field(description=RUN)


def compared(
    first: RunData, second: RunData, names: tuple[str, str] | None = None
) -> dict[str, Any]:
    """Return two runs compared: the case fields that differ, their deviations and quantities.

    Parameters
    ----------
    names
        What to call the two runs; their folders where None.
    """
    found = results.compare_runs(first, second, split_lists=True)
    one, two = names or (str(first.directory), str(second.directory))
    left, right = found.deviations
    return {
        "left": one,
        "right": two,
        "case": [{"path": path, "left": a, "right": b} for path, a, b in found.case],
        "deviations": {"left": list(left), "right": list(right)},
        "quantities": [
            {
                "name": row.key,
                "left": row.first,
                "right": row.second,
                "relative_difference": row.share,
            }
            for row in sorted(found.quantities, key=lambda row: row.key)
        ],
    }


def _compare_runs(project: Project, given: CompareRuns) -> Answer:
    first, second = (held_folder(project, run) for run in (given.first, given.second))
    names = within(project, first), within(project, second)
    return Answer(compared(RunData.open(first), RunData.open(second), names))


class SetValue(Arguments):
    """What ``set_value`` takes."""

    item: str = Field(description=ITEM)
    path: str = Field(
        description="A path in the case file, such as boundary_conditions.bias_V. In a study, "
        "models.<kind> takes the name of a model, and variables.<name> defines a variable."
    )
    value: JsonValue = Field(default=None, description="The value to set.")
    expression: str | None = Field(
        default=None, description="An expression that defines the variable, in place of a value."
    )
    unit: str | None = Field(
        default=None,
        description="The variable's unit. Without it the variable keeps the unit it has, and a "
        "new one is dimensionless.",
    )
    reset: bool = Field(
        default=False,
        description="Return a model's value to its default, or a study's to its model's, or "
        "remove a variable.",
    )

    @property
    def variable(self) -> str | None:
        """The variable that the path names, None where it names a value of the case."""
        return self.path.removeprefix(VARIABLES) if self.path.startswith(VARIABLES) else None

    @property
    def number(self) -> int | float | None:
        """The value where it is a number, else None."""
        value = self.value
        return value if isinstance(value, int | float) and not isinstance(value, bool) else None


SetRule = Literal["one", "bare", "no_variable", "of_model", "unit", "nothing", "number"]
"""What a refused ``set_value`` breaks, in the order in which :func:`refused_set` asks."""


def refused_set(kind: ItemKind, given: SetValue) -> SetRule | None:
    """Return the rule that the arguments of a ``set_value`` break, or None where they break none.

    The library's calls take a value of nothing as its removal, so that a call which meant to set
    a value would remove the one that stood.
    """
    has_value, variable = "value" in given.model_fields_set, given.variable
    if sum((has_value, given.expression is not None, given.reset)) != 1:
        return "one"
    if given.path in ("variables", VARIABLES):
        return "bare"
    if variable is None and (given.expression is not None or given.unit is not None):
        return "no_variable"
    if variable is not None and kind != "study":
        return "of_model"
    if given.reset and given.unit is not None:
        return "unit"
    if has_value and given.value is None:
        return "nothing"
    if variable is not None and has_value and given.number is None:
        return "number"
    return None


def set_refusal(rule: SetRule, kind: ItemKind, given: SetValue, mark: str = "") -> str:
    """Return the words of a refused ``set_value``.

    Parameters
    ----------
    mark
        What the reader writes before the name of an argument, such as a command's ``--``.
    """
    path = given.path
    words: dict[SetRule, str] = {
        "one": f"Give one of a value, {mark}expression and {mark}reset.",
        "bare": f"Name the variable, as {VARIABLES}<name>.",
        "no_variable": f"{mark}expression and {mark}unit define a variable of a study. "
        f"Its path is {VARIABLES}<name>, and not {path}.",
        "of_model": f"A study alone defines variables, and {given.item} is a {kind} model.",
        "unit": f"{mark}reset removes the variable. Leave out {mark}unit.",
        "nothing": f"The value of {path} reads as nothing. Give a value, or {mark}reset to go "
        "back to the model's or the default one.",
        "number": f"The variable {given.variable} takes a number, and not {worded(given.value)}. "
        f"Give an expression with {mark}expression.",
    }
    return words[rule]


def _set_value(project: Project, given: SetValue) -> Answer:
    kind, name = split_reference(given.item)
    rule = refused_set(kind, given)
    if rule is not None:
        raise InvalidValueError(set_refusal(rule, kind, given))
    held(project, kind, name)
    path, variable = given.path, given.variable
    stood = project.problems()
    payload: dict[str, Canonicalisable] = {
        "project": str(project.root),
        "item": given.item,
        "path": path,
        "value": given.value,
    }
    # Held through the change, so that no other write falls between it and what stood before.
    with project_lock(project.root):
        before = {path: own_value(project, kind, name, path)}
        ladder = own_value(project, kind, name, CONTINUATION)
        if variable is not None:
            project.studies.set_variable(
                name, variable, value=given.number, expression=given.expression, unit=given.unit
            )
        elif kind == "study":
            # Without a value it removes the study's own; a model's is reset in the model alone.
            project.studies.set_value(name, path, given.value)
            before |= switched_off(project, name, ladder)
        elif given.reset:
            project.models.set_values(kind, name, {}, resets=(path,))
        else:
            project.models.set_value(kind, name, path, given.value)
    if variable is not None:
        written = project.studies.case(name).variables.get(variable)
        # The unit that the variable kept, where none is given.
        unit = None if written is None else str(written.get("unit", "dimensionless"))
        payload |= {"expression": given.expression, "unit": unit}
    # A value taken from a model can leave its studies refused, and the change is written.
    given_rise = project.problems_since(stood, kind, name, path)
    payload["problems"] = [problem.summary() for problem in given_rise]
    return Answer(payload, item=f"{kind}/{name}", before=before)


def switched_off(
    project: Project, study: str, stood: Canonicalisable
) -> dict[str, Canonicalisable]:
    """Return a study's continuation as it stood, where a change of its physics model set it."""
    now = own_value(project, "study", study, CONTINUATION)
    return {} if now == stood else {CONTINUATION: stood}


ACTIONS: tuple[Action, ...] = (
    Action(
        "list_project",
        "read",
        "List the project's models, its studies with the models that each reads, their runs, the "
        "newest first, and sweeps, and the problems of the project. A run is stale where its "
        "models have changed since.",
        Arguments,
        (
            "Project.items",
            "Project.problems",
            "ProjectModels.studies_by_model",
            "ProjectRuns.newest_first",
            "ProjectRuns.each_staleness",
            "ProjectRuns.state",
            "ProjectRuns.sweeps",
        ),
        _list_project,
    ),
    Action(
        "read_item",
        "read",
        "Read the values of a study, each with its unit and the model that owns it, and its "
        "variables; or each value of a model that is away from its default. With a path, the "
        "value there alone.",
        ReadItem,
        ("Project.changes", "Project.value", "ProjectStudies.case", "ProjectStudies.values"),
        _read_item,
    ),
    Action(
        "forecast_study",
        "read",
        "Say which stages a run of a study would build and which it would reuse, and how long "
        "the same stages took in the newest run that built them. Nothing is run.",
        ForecastStudy,
        (
            "ProjectStudies.preflight",
            "ProjectStudies.plan_sweep",
            "ProjectStudies.plan_mesh_check",
            "ProjectStudies.sweep_estimate",
        ),
        _forecast_study,
    ),
    Action(
        "compare_runs",
        "read",
        "Compare two runs: the values in which their cases differ, each one's deviations from "
        "the validated defaults, and each quantity side by side.",
        CompareRuns,
        (),
        _compare_runs,
    ),
    Action(
        "set_value",
        "change",
        "Set one value of a study or a model, or take it away with reset. Give one of value, "
        "expression and reset. The edited file is checked first, and nothing is written where it "
        "is refused. The answer lists each new problem that the change gives the project. A study "
        "that sets no numerics.continuation and is given a physics model without a ladder is given "
        "none there too, which stays when the model is changed again.",
        SetValue,
        (
            "Project.problems_since",
            "ProjectModels.set_value",
            "ProjectModels.set_values",
            "ProjectStudies.set_value",
            "ProjectStudies.set_variable",
        ),
        _set_value,
    ),
)
"""The actions that a command prints the answers of."""
