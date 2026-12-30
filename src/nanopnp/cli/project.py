"""The project commands that list its items, read, change and forecast them."""

from __future__ import annotations

import argparse
import dataclasses
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.cli.common import _common, _refuse
from nanopnp.cli.models import _open, _print, _value
from nanopnp.core.errors import InvalidValueError, listed

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Mapping, Sequence

    from nanopnp.api.project import Preflight, Project
    from nanopnp.api.project.runs import Staleness
    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.project import ItemKind

_VARIABLES = "variables."

_STATES = {
    "solved": "solved",
    "removed": "solved, and its fields removed from the store",
    "unsolved": "not solved",
}


def _held(project: Project, kind: ItemKind, name: str) -> str:
    from nanopnp.api.project import ProjectError

    names = project.items(kind)
    if name not in names:
        noun = "study" if kind == "study" else f"{kind} model"
        held = f"It holds {listed(names)}." if names else "It holds none."
        raise ProjectError(f"The project holds no {noun} {name}. {held}")
    return name


def _study(project: Project, given: str) -> str:
    # `project list` prints a study as study/<name>, and no item's name holds a slash.
    return _held(project, "study", given.removeprefix("study/"))


def _item(args: argparse.Namespace) -> tuple[ItemKind, str]:
    from nanopnp.io.project import split_reference

    try:
        return split_reference(args.item)
    except InvalidValueError as error:
        _refuse(args, str(error))


def _within(project: Project, folder: Path) -> str:
    return folder.relative_to(project.root).as_posix()


def _stale_words(stale: bool | None) -> str:
    if stale is None:
        return "not known whether it is out of date, because its files do not read"
    return "out of date" if stale else "up to date"


def _project_list(args: argparse.Namespace) -> int:
    from nanopnp.core.errors import NanopnpError
    from nanopnp.io.models import MODEL_KINDS

    project = _open(args)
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
    lines = [f"project   {project.name} in {project.root}"]
    lines += [f"{kind}/{name}" for kind, names in models.items() for name in names]
    studies: list[Canonicalisable] = []
    for study, own in runs.items():
        reads = (
            None
            if readers is None
            else [f"{kind}/{name}" for (kind, name), users in readers.items() if study in users]
        )
        lines.append(
            f"study/{study}: "
            + ("its models are not known" if reads is None else f"reads {listed(reads)}")
        )
        shown: list[Canonicalisable] = []
        for run in own:
            state, staleness = project.runs.state(run), found[run]
            stale = None if staleness is None else staleness.stale
            shown.append({"run": _within(project, run), "state": state, "stale": stale})
            lines.append(
                f"  run     {_within(project, run)}: {_STATES[state]}; {_stale_words(stale)}"
            )
        sweeps = [_within(project, sweep) for sweep in project.runs.sweeps(study)]
        lines += [f"  sweep   {sweep}" for sweep in sweeps]
        studies.append({"name": study, "models": reads, "runs": shown, "sweeps": sweeps})
    problems = project.problems()
    lines += [
        f"problem   {'' if problem.item is None else f'{problem.item}: '}{problem.message}"
        for problem in problems
    ]
    payload: dict[str, Canonicalisable] = {
        "name": project.name,
        "models": models,
        "studies": studies,
        "problems": [problem.summary() for problem in problems],
    }
    return _print(args, project, payload, lines)


def _study_rows(values: Sequence[Mapping[str, Canonicalisable]]) -> list[list[str]]:
    rows = []
    for value in values:
        owner = str(value["kind"])
        if owner != "study" and value["study"] is not None:
            owner = f"study, in place of {_value(value['model'])} of the {owner} model"
        rows.append([str(value["path"]), _value(value["value"]), str(value["unit"]), owner])
    return rows


def _project_get(args: argparse.Namespace) -> int:
    kind, name = _item(args)
    project = _open(args)
    _held(project, kind, name)
    if kind == "study":
        payload, rows = _study_values(project, name, args.path)
    else:
        payload, rows = _model_changes(project, kind, name, args.path)
    # Aligned by hand and not cut, so that a value can be copied whole.
    widths = [max(len(row[column]) for row in rows) for column in range(3)] if rows else []
    lines = [
        "  ".join([*(cell.ljust(width) for cell, width in zip(row, widths, strict=False)), row[3]])
        for row in rows
    ]
    none = f"{args.item} sets no value away from its default"
    return _print(args, project, {"item": args.item, **payload}, lines or [none])


def _study_values(
    project: Project, name: str, path: str | None
) -> tuple[dict[str, Canonicalisable], list[list[str]]]:
    from nanopnp.api.project import ProjectError
    from nanopnp.api.project.studies import described
    from nanopnp.io.models import owner_of

    defined = project.studies.case(name).variables if _reads_variables(path) else {}
    values: list[dict[str, Canonicalisable]] = []
    if path is not None and path.startswith(_VARIABLES):
        variable = path.removeprefix(_VARIABLES)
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
                    "value": read,
                }
            ]
    rows = _study_rows(values)
    variables = {each: dict(written) for each, written in defined.items()}
    for each, written in variables.items():
        said = written["value"] if "value" in written else written["expression"]
        rows.append([f"{_VARIABLES}{each}", _value(said), str(written.get("unit", "")), "study"])
    return {"values": values, "variables": variables}, rows


def _reads_variables(path: str | None) -> bool:
    return path is None or path.startswith(_VARIABLES)


def _model_changes(
    project: Project, kind: ItemKind, name: str, path: str | None
) -> tuple[dict[str, Canonicalisable], list[list[str]]]:
    from nanopnp.api.project.studies import described
    from nanopnp.io.defaults import Change
    from nanopnp.io.models import owner_of

    changes = [each for each in project.changes(kind, name) if path in (None, each.path)]
    if path is not None and not changes:
        read = project.value(kind, name, path)
        changes = [Change(path, "value", owner_of(path), read, None)]
    rows = []
    for change in changes:
        instead = "" if change.default is None else f", in place of {_value(change.default)}"
        rows.append(
            [
                change.path,
                _value(change.value),
                described(change.path)[0],
                f"{change.owner}{instead}",
            ]
        )
    return {"changes": [change.summary() for change in changes]}, rows


def _project_set(args: argparse.Namespace) -> int:
    from nanopnp.sweep.generate import cell_value

    kind, name = _item(args)
    given = [args.value is not None, args.expression is not None, args.reset]
    if sum(given) != 1:
        _refuse(args, "Give one of a value, --expression and --reset.")
    if args.path in ("variables", _VARIABLES):
        _refuse(args, f"Name the variable, as {_VARIABLES}<name>.")
    variable = args.path.removeprefix(_VARIABLES) if args.path.startswith(_VARIABLES) else None
    if variable is None and (args.expression is not None or args.unit is not None):
        _refuse(
            args,
            "--expression and --unit define a variable of a study. "
            f"Its path is {_VARIABLES}<name>, and not {args.path}.",
        )
    if variable is not None and kind != "study":
        _refuse(args, f"A study alone defines variables, and {args.item} is a {kind} model.")
    if args.reset and args.unit is not None:
        _refuse(args, "--reset removes the variable. Leave out --unit.")
    value = None if args.value is None else cell_value(args.value)
    number = value if isinstance(value, int | float) and not isinstance(value, bool) else None
    if args.value is not None and value is None:
        # A script's empty variable would else remove the value it meant to set.
        _refuse(
            args,
            f"The value of {args.path} reads as nothing. Give a value, or --reset to go back to "
            "the model's or the default one.",
        )
    if variable is not None and value is not None and number is None:
        _refuse(
            args,
            f"The variable {variable} takes a number, and not {_value(value)}. Give an expression "
            "with --expression.",
        )
    unit = args.unit or "dimensionless"
    project = _open(args)
    _held(project, kind, name)
    payload: dict[str, Canonicalisable] = {"item": args.item, "path": args.path, "value": value}
    if variable is not None:
        project.studies.set_variable(
            name, variable, value=number, expression=args.expression, unit=unit
        )
        payload |= {"expression": args.expression, "unit": None if args.reset else unit}
    elif kind == "study":
        # Without a value it removes the study's own; a model's is reset in the model alone.
        project.studies.set_value(name, args.path, value)
    elif args.reset:
        project.models.set_values(kind, name, {}, resets=(args.path,))
    else:
        project.models.set_value(kind, name, args.path, value)
    if args.reset:
        line = f"reset {args.path} of {args.item}"
    else:
        said = _value(value) if args.expression is None else args.expression
        line = f"set {args.path} of {args.item} to {said}"
    return _print(args, project, payload, [line])


def _project_forecast(args: argparse.Namespace) -> int:
    from nanopnp.sweep.estimate import words

    project = _open(args)
    name = _study(project, args.study)
    found = project.studies.preflight(name)
    payload: dict[str, Canonicalisable] = {
        "study": name,
        "builds": list(found.builds),
        "reuses": list(found.reuses),
        "timed": None
        if found.timed is None
        else {"seconds": found.timed[0], "run": _within(project, found.timed[1])},
        "own": list(found.own),
        "outputs": list(found.outputs),
    }
    lines = [
        f"study     {name}",
        f"builds    {listed(found.builds) if found.builds else 'nothing'}",
        f"reuses    {listed(found.reuses) if found.reuses else 'nothing'}",
        f"time      {_time_words(project, found)}",
        f"sets      {listed(found.own) if found.own else 'nothing'}",
        f"outputs   {listed(found.outputs)}",
    ]
    if args.sweep or args.mesh_check:
        studies = project.studies
        planned = studies.plan_sweep(name) if args.sweep else studies.plan_mesh_check(name)
        rebuilds = planned.forecast()
        points = len(planned.plan.points)
        estimate = studies.sweep_estimate(name, planned) if args.sweep else None
        payload |= {
            "points": points,
            "forecast": rebuilds.summary(),
            "estimate": None if estimate is None else dataclasses.asdict(estimate),
        }
        counted = [f"{count} {stage}" for stage, count in rebuilds.builds.items() if count]
        lines += [
            f"{'sweep' if args.sweep else 'meshes':<9} {points} points",
            f"builds    {listed(counted) if counted else 'nothing'}",
            *(f"warning   {line}" for line in rebuilds.warnings()),
            f"estimate  {words(estimate, at='workers', of='this study')}"
            if estimate is not None
            else "estimate  none: the finer meshes take longer than any run on record.",
        ]
    return _print(args, project, payload, lines)


def _time_words(project: Project, found: Preflight) -> str:
    if not found.builds:
        return "nothing is left to build"
    if found.timed is None:
        return "no estimate, because no run on record built all of these stages"
    seconds, run = found.timed
    return f"{seconds:.1f} s for these stages in {_within(project, run)}"


def _plan_flags(parser: argparse.ArgumentParser, sweep: str, mesh_check: str) -> None:
    either = parser.add_mutually_exclusive_group()
    either.add_argument("--sweep", action="store_true", help=sweep)
    either.add_argument("--mesh-check", action="store_true", help=mesh_check)


def register_actions(actions: Subparsers) -> None:
    """Add the actions on a project's items to the ``project`` group."""
    found = _common(
        actions.add_parser(
            "list",
            help="List the models, studies, runs, sweeps and problems of a project.",
            description="List each model, and each study with the models it reads, its runs with "
            "the newest first, and its sweeps. A run is out of date where its models have changed "
            "since. The problems come last.",
        )
    )
    found.add_argument("project", type=Path, help="The project folder.")
    found.set_defaults(handler=_project_list, parser=found)

    get = _common(
        actions.add_parser(
            "get",
            help="Read the values of a study or a model.",
            description="Print each value that a study shows, with its unit and the model that "
            "owns it, and each of its variables. For a model, print each value away from its "
            "default. With a path, print the value there alone.",
        )
    )
    get.add_argument("project", type=Path, help="The project folder.")
    get.add_argument("item", help="study/<name>, or <kind>/<name> of a model.")
    get.add_argument(
        "path",
        nargs="?",
        default=None,
        help="A path in the case file, such as boundary_conditions.bias_V, or variables.<name>.",
    )
    get.set_defaults(handler=_project_get, parser=get)

    put = _common(
        actions.add_parser(
            "set",
            help="Change one value of a study or a model.",
            description="Write one value into the study's or the model's file. The edited file is "
            "checked first, and nothing is written where it is refused. In a study, "
            "models.<kind> takes the name of a model, and variables.<name> defines a variable.",
        )
    )
    put.add_argument("project", type=Path, help="The project folder.")
    put.add_argument("item", help="study/<name>, or <kind>/<name> of a model.")
    put.add_argument(
        "path",
        help="A path in the case file, such as boundary_conditions.bias_V, or variables.<name>.",
    )
    put.add_argument(
        "value",
        nargs="?",
        default=None,
        help="The value: a number, a word or a list as YAML writes it. Put -- before a "
        "value that starts with a hyphen and is no plain number.",
    )
    put.add_argument("--expression", default=None, help="Define the variable by an expression.")
    put.add_argument(
        "--unit", default=None, help="The variable's unit. The default is dimensionless."
    )
    put.add_argument(
        "--reset",
        action="store_true",
        help="Return a model's value to its default, or a study's to its model's. Remove a "
        "variable.",
    )
    put.set_defaults(handler=_project_set, parser=put)

    forecast = _common(
        actions.add_parser(
            "forecast",
            help="Say what a run of a study builds, and how long that took last time.",
            description="Print the stages that a run builds and those that it reuses. Print too "
            "how long the same stages took in the newest run that built them. No stage runs, and "
            "no file is written.",
        )
    )
    forecast.add_argument("project", type=Path, help="The project folder.")
    forecast.add_argument("study", help="The study's name.")
    _plan_flags(
        forecast,
        "Say what the study's sweep builds too, and estimate its time.",
        "Say what the study's mesh check builds too. No time is given for it.",
    )
    forecast.set_defaults(handler=_project_forecast, parser=forecast)
