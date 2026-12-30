"""The project commands that list its items, read and change them, and forecast and run a study."""

from __future__ import annotations

import argparse
import dataclasses
import re
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from nanopnp.cli.common import (
    _common,
    _emit,
    _positive_int,
    _progress,
    _progress_flag,
    _refuse,
)
from nanopnp.cli.models import _open, _print, _value
from nanopnp.core.errors import InvalidValueError, listed

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Iterable, Mapping, Sequence

    from nanopnp.api.project import Preflight, Problem, Project
    from nanopnp.api.project.runs import Staleness
    from nanopnp.api.solver import RunEvent, SolveOutcome
    from nanopnp.cli.common import Subparsers, _Progress
    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.project import ItemKind

_VARIABLES = "variables."

_STATES = {
    "solved": "solved",
    "removed": "solved, and its fields removed from the store",
    "unsolved": "not solved",
}


_SECONDS = {"s": 1.0, "min": 60.0, "h": 3600.0}

_LIMIT = re.compile(r"(\d+(?:\.\d*)?|\.\d+)\s*(s|min|h)")

_clock = time.monotonic
"""The clock that a time limit is read from."""


class _Limit(NamedTuple):
    # A time limit as it was typed, which the command's words name, and in seconds.
    text: str
    seconds: float


def _time_limit(text: str) -> _Limit:
    found = _LIMIT.fullmatch(text.strip())
    if found is None:
        raise argparse.ArgumentTypeError(
            f"{text!r} is not a time. Write a number with s, min or h, such as 90s or 2h."
        )
    number, unit = found.groups()
    seconds = float(number) * _SECONDS[unit]
    if not seconds > 0.0:
        raise argparse.ArgumentTypeError(f"The time limit is {text.strip()}. It must be over 0 s.")
    return _Limit(f"{number} {unit}", seconds)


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

    project = _open(args, index=False)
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
    lines += _problem_lines(problems)
    payload: dict[str, Canonicalisable] = {
        "name": project.name,
        "models": models,
        "studies": studies,
        "problems": [problem.summary() for problem in problems],
    }
    return _print(args, project, payload, lines)


def _problem_lines(problems: Iterable[Problem]) -> list[str]:
    return [
        f"problem   {'' if problem.item is None else f'{problem.item}: '}{problem.message}"
        for problem in problems
    ]


def _study_rows(values: Sequence[Mapping[str, Canonicalisable]]) -> list[list[str]]:
    rows = []
    for value in values:
        owner = str(value["kind"])
        if owner != "study" and value["own"]:
            owner = f"study, in place of {_value(value['model'])} of the {owner} model"
        rows.append([str(value["path"]), _value(value["value"]), str(value["unit"]), owner])
    return rows


def _project_get(args: argparse.Namespace) -> int:
    kind, name = _item(args)
    project = _open(args, index=False)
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
                    "own": False,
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
    from nanopnp.sweep.generate import typed_value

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
    value = None if args.value is None else typed_value(args.path, args.value)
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
    project = _open(args)
    _held(project, kind, name)
    stood = project.problems()
    unit: str | None = None
    payload: dict[str, Canonicalisable] = {"item": args.item, "path": args.path, "value": value}
    if variable is not None:
        project.studies.set_variable(
            name, variable, value=number, expression=args.expression, unit=args.unit
        )
        # The one it kept, where none is given.
        unit = _unit_of(project, name, variable)
        payload |= {"expression": args.expression, "unit": unit}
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
        line = " ".join(filter(None, [f"set {args.path} of {args.item} to {said}", unit]))
    # A value taken from a model can leave its studies refused, and the change is written.
    given_rise = project.problems_since(stood, kind, name, args.path)
    payload["problems"] = [problem.summary() for problem in given_rise]
    return _print(args, project, payload, [line, *_problem_lines(given_rise)])


def _unit_of(project: Project, study: str, variable: str) -> str | None:
    written = project.studies.case(study).variables.get(variable)
    return None if written is None else str(written.get("unit", "dimensionless"))


def _project_forecast(args: argparse.Namespace) -> int:
    from nanopnp.sweep.estimate import words

    project = _open(args, index=False)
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
            else "estimate  none: the finer meshes take longer than any run on record."
            if counted
            else "estimate  nothing is left to build",
        ]
    return _print(args, project, payload, lines)


def _time_words(project: Project, found: Preflight) -> str:
    if not found.builds:
        return "nothing is left to build"
    if found.timed is None:
        return "no estimate, because no run on record built all of these stages"
    seconds, run = found.timed
    return f"{seconds:.1f} s for these stages in {_within(project, run)}"


class _Watched:
    # Follows a run's events: prints them where asked, and keeps the last stage that started and
    # whether any did.
    def __init__(self, progress: _Progress | None, *, planned: bool) -> None:
        self.stage: str | None = None
        self.ran = False
        self._progress = progress
        # A study's own messages repeat its stages and rungs; a plan's count its points.
        self._planned = planned

    def __call__(self, event: RunEvent) -> None:
        from nanopnp.api.solver import Progress, Rung, Stage

        if isinstance(event, Stage):
            self.stage = event.name
        self.ran = self.ran or isinstance(event, Stage | Progress)
        if self._progress is None:
            return
        if isinstance(event, Stage):
            self._progress(event.name, event.index, event.total)
        elif isinstance(event, Rung):
            self._progress.rung(**dataclasses.asdict(event))
        elif isinstance(event, Progress) and self._planned:
            self._progress.message(event.message)


def _project_run(args: argparse.Namespace) -> int:
    # First, since the limit counts all of the command's work.
    began = _clock()
    project = _open(args)
    name = _study(project, args.study)
    planned = args.sweep or args.mesh_check
    watched = _Watched(_progress(args), planned=planned)
    limit: _Limit | None = args.time_limit
    outcome = project.studies.run(
        name,
        what="sweep" if args.sweep else "mesh-check" if args.mesh_check else "study",
        time_limit_s=None if limit is None else limit.seconds,
        started=began,
        threads=args.threads or 1,
        on_event=watched,
        clock=_clock,
    )
    refusal = outcome.refusal
    payload: dict[str, Canonicalisable] = {
        "project": str(project.root),
        "study": name,
        "state": outcome.state,
        "directory": None if outcome.directory is None else str(outcome.directory),
        "seconds": outcome.seconds,
        "limit_reached": outcome.limit_reached,
        "refusal": None if refusal is None else dataclasses.asdict(refusal),
    }
    held, lines = _dataset(outcome) if planned else _run_record(project, outcome)
    if outcome.state == "finished":
        _emit(payload | held, lines, as_json=_as_json(args))
        return outcome.exit_code
    if _as_json(args):
        _emit(payload | held, [], as_json=True)
    if refusal is None:
        words = _cancelled_words(project, outcome, limit, watched, held)
    else:
        # A sweep refused as it was planned ran nothing, as its refusal says.
        ran = planned and (watched.ran or held["dataset"] is not None)
        kept = _points_words(project, outcome, watched, held) if ran else None
        words = " ".join(filter(None, [str(refusal), kept]))
    print(f"nanopnp project run: {words}", file=sys.stderr)
    return outcome.exit_code


def _as_json(args: argparse.Namespace) -> bool:
    return bool(getattr(args, "json", False))


def _run_record(
    project: Project, outcome: SolveOutcome
) -> tuple[dict[str, Canonicalisable], list[str]]:
    from nanopnp.api.session import Session
    from nanopnp.cli.reading import run_lines, trust_lines
    from nanopnp.io.runs import read_record

    directory = outcome.directory
    if directory is None:
        return {"record": None, "trust": None}, []
    trust = project.runs.trust(directory)
    held: dict[str, Canonicalisable] = {
        "record": read_record(directory).document(),
        "trust": trust.document(),
    }
    return held, [*run_lines(Session.read(directory)), *trust_lines(trust)]


def _dataset(outcome: SolveOutcome) -> tuple[dict[str, Canonicalisable], list[str]]:
    from nanopnp.cli.reading import dataset_lines
    from nanopnp.sweep.collect import DATASET_FILENAME, read_dataset

    if outcome.directory is None:
        return {"dataset": None}, []
    dataset = read_dataset(outcome.directory)
    lines = dataset_lines(outcome.directory / DATASET_FILENAME, dataset)
    return {"dataset": dict(dataset.summary)}, lines


def _points_words(
    project: Project,
    outcome: SolveOutcome,
    watched: _Watched,
    held: Mapping[str, Canonicalisable],
) -> str:
    from nanopnp.io.project import SWEEPS_FOLDER
    from nanopnp.sweep.collect import DATASET_FILENAME

    dataset = held["dataset"]
    if dataset is not None and outcome.directory is not None:
        finished = dict(dataset["counts"]).get("ok", 0)
        return (
            f"{finished} of {dataset['points']} points finished. The dataset is "
            f"{outcome.directory / DATASET_FILENAME}."
        )
    if not watched.ran:
        return "No point ran."
    return (
        "The points that finished are in no dataset. Each one's record is in the sweep's folder, "
        f"in {project.root / SWEEPS_FOLDER}."
    )


def _cancelled_words(
    project: Project,
    outcome: SolveOutcome,
    limit: _Limit | None,
    watched: _Watched,
    held: Mapping[str, Canonicalisable],
) -> str:
    planned = "dataset" in held
    if watched.stage is not None:
        where = f"in the stage {watched.stage}"
    elif planned and outcome.directory is None:
        where = "while the points were planned"
    else:
        where = "before the first stage started"
    said = "The run was cancelled"
    if outcome.limit_reached and limit is not None:
        said = f"The time limit of {limit.text} was reached"
    kept = (
        _points_words(project, outcome, watched, held)
        if planned
        else "The run was cancelled and left no result. The store keeps each stage that finished."
    )
    return f"{said} {where}. {kept}"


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
            "checked first, and nothing is written where it is refused. A change that gives "
            "the project a new problem, such as a study that can no longer run, is written, and "
            "the problem is printed. In a study, "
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
        "--unit",
        default=None,
        help="The variable's unit. Without it the variable keeps the unit it has, and a new one is "
        "dimensionless.",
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

    run = _common(
        actions.add_parser(
            "run",
            help="Run a study, its sweep or its mesh check, under a time limit where one is given.",
            description="Run a study to its end in a process of its own, and print the run as "
            "'nanopnp inspect' does. A sweep runs one point at a time, and prints its dataset. "
            "A run that reaches its time limit is cancelled, stops within 15 s and leaves no "
            "result. A sweep keeps each point that finished.",
        )
    )
    run.add_argument("project", type=Path, help="The project folder.")
    run.add_argument("study", help="The study's name.")
    _plan_flags(
        run,
        "Run the sweep that the study's sweep file describes.",
        "Run the study on its own mesh and on three finer ones, and estimate the mesh error.",
    )
    run.add_argument(
        "--time-limit",
        type=_time_limit,
        default=None,
        metavar="TIME",
        help="The longest the command works, as a number with s, min or h, such as 30min. It "
        "counts everything from the start: the reading, the mesh, the solve and the writing. "
        "The default is no limit.",
    )
    run.add_argument(
        "--threads",
        type=_positive_int,
        default=None,
        help="The count of threads of the solve's linear algebra. The default is 1.",
    )
    _progress_flag(run)
    run.set_defaults(handler=_project_run, parser=run)
