"""The model commands: who uses a project's models, their forks, and the library of models."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from nanopnp.cli.common import _common, _emit, _refuse
from nanopnp.core.errors import EXIT_OK, NanopnpError, listed, worded

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Iterable, Mapping, Sequence

    from nanopnp.api.project import Project
    from nanopnp.api.project.library import LibraryModel, ModelSource
    from nanopnp.api.project.models import ModelUsers
    from nanopnp.api.project.runs import Staleness
    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable

# Written out, as `io/models/` lists them, so that building the parser imports no reader.
_KINDS = ("molecular", "continuum", "physics")
_LIBRARIES = ("user", "presets")
_SOURCES: tuple[ModelSource, ...] = ("project", "user", "presets")


def _open(args: argparse.Namespace, *, index: bool = True) -> Project:
    from nanopnp.api.project import Project

    return Project.open(args.project, index=index)


def _print(
    args: argparse.Namespace,
    project: Project,
    payload: dict[str, Canonicalisable],
    lines: Sequence[str],
) -> int:
    as_json = bool(getattr(args, "json", False))
    _emit({"project": str(project.root), **payload}, lines, as_json=as_json)
    return EXIT_OK


def _value(value: object) -> str:
    return "not set" if value is None else worded(value)


def _users_words(users: ModelUsers) -> str:
    words = [
        f"{label} {listed(names)}"
        for label, names in (
            ("studies", users.studies),
            ("sweeps of", users.sweeps),
            ("forks", users.forks),
            ("paired with", users.pairings),
        )
        if names
    ]
    return f"used by {'; '.join(words)}" if words else "used by nothing"


def _named(heading: str, names: Iterable[str]) -> list[str]:
    found = list(names)
    return [f"{heading}:", *(f"  {name}" for name in found)] if found else [f"{heading}: none"]


def _refused_lines(refused: Mapping[str, str]) -> list[str]:
    return [f"{each:<8} refused: {said}" for each, said in refused.items()]


def _model_list(args: argparse.Namespace) -> int:
    if args.unused and args.source in _LIBRARIES:
        _refuse(args, "--unused lists the project's own models. Leave out --source.")
    project = _open(args)
    source: ModelSource | None = "project" if args.unused else args.source
    found: list[LibraryModel] = []
    refused: dict[str, str] = {}
    for each in _SOURCES if source is None else (source,):
        try:
            found += project.library.models(each)
        except NanopnpError as error:
            if source is not None:
                raise
            # A library that nobody named leaves the other models listed.
            refused[each] = str(error)
    if args.unused:
        unused = set(project.models.unused())
        found = [model for model in found if (model.kind, model.name) in unused]
    models: list[Canonicalisable] = []
    lines: list[str] = []
    for model in found:
        entry = model.summary()
        line = f"{model.source:<8} {model.kind:<10} {model.name}"
        notes = [] if model.version is None else [f"version {model.version}"]
        if model.source == "project":
            users = project.models.used_by(model.kind, model.name)
            entry["used_by"] = users.summary()
            notes = [_users_words(users)]
            if model.newer:
                notes.append("an update is offered")
        models.append(entry)
        lines.append(f"{line}: {'; '.join(notes)}")
    lines += _refused_lines(refused)
    return _print(args, project, {"models": models, "refused": {**refused}}, lines or ["no models"])


def _model_users(args: argparse.Namespace) -> int:
    project = _open(args)
    models = project.models
    users = models.used_by(args.kind, args.name)
    built = models.built_on(args.kind, args.name)
    impact = models.impact(args.kind, args.name)
    lines = [f"{args.kind} {args.name}", f"  {_users_words(users)}"]
    if built.source is not None:
        lines.append(f"  a fork of {built.source}")
    if built.copy_of is not None:
        lines.append(f"  a copy of {built.copy_of}")
    if built.molecular is not None:
        lines.append(f"  built alone over the molecular model {built.molecular}")
    if built.origin is not None:
        origin = built.origin
        lines.append(f"  taken from {origin.library}: {origin.name}, version {origin.version}")
    lines += _named("studies an edit reaches", impact.studies)
    lines += _named("finished runs an edit can put out of date", impact.runs)
    payload: dict[str, Canonicalisable] = {
        "kind": args.kind,
        "name": args.name,
        "used_by": users.summary(),
        "built_on": built.summary(),
        "impact": impact.summary(),
    }
    return _print(args, project, payload, lines)


def _stale_lines(found: Staleness) -> list[str]:
    lines = [f"  {found.unread}"] if found.unread else []
    for kind, model, path, recorded, now in found.changes:
        # A file that no longer reads, or models refused at no one path, give their sentence.
        told = not path or path.endswith(".yaml")
        change = _value(now) if told else f"{path}: {_value(recorded)} -> {_value(now)}"
        lines.append(f"  {kind} {model}: {change}")
    lines += [f"  {name}: the parameter set was changed or removed" for name in found.sets]
    lines += [f"  {name}: the project no longer holds this model" for name in found.missing]
    return lines


def _model_stale(args: argparse.Namespace) -> int:
    from nanopnp.api.project import ProjectError

    project = _open(args)
    studies = project.items("study")
    if args.study is not None:
        if args.study not in studies:
            raise ProjectError(f"The project holds no study {args.study!r}.")
        studies = (args.study,)
    runs: list[Canonicalisable] = []
    lines: list[str] = []
    for study in studies:
        for run in project.runs.stale(study):
            found = project.runs.staleness(run)
            # A project's runs may be kept elsewhere, by a link or by a member's old folder.
            inside = run.is_relative_to(project.root)
            where = (run.relative_to(project.root) if inside else run).as_posix()
            runs.append({"study": study, "run": where, **found.summary()})
            lines += [f"{where} (study {study})", *_stale_lines(found)]
    return _print(args, project, {"runs": runs}, lines or ["no finished run is out of date"])


def _model_fork(args: argparse.Namespace) -> int:
    from nanopnp.api.project import ProjectError

    project = _open(args)
    line = f"forked {args.kind} {args.source} as {args.name}"
    if args.study is None:
        written = project.models.fork(args.kind, args.source, args.name)
    else:
        # The study says which model is forked, so a source it does not name is a mistake.
        if args.study not in project.models.used_by(args.kind, args.source).studies:
            raise ProjectError(
                f"The project's study {args.study!r} names no {args.kind} model {args.source!r}. "
                "Give the model that the study names."
            )
        written = project.models.fork_for_study(args.study, args.kind, args.name)
        line += f", which the study {args.study} now names"
    payload: dict[str, Canonicalisable] = {
        "kind": args.kind,
        "source": args.source,
        "name": args.name,
        "study": args.study,
        "path": str(written),
    }
    return _print(args, project, payload, [line])


def _model_send_back(args: argparse.Namespace) -> int:
    project = _open(args)
    source = project.models.built_on(args.kind, args.name).source
    sent = project.models.send_back(args.kind, args.name, check=not args.yes)
    written = args.yes and bool(sent.values)
    if not sent.values:
        lines = [f"{args.kind} {args.name} holds no value of its own"]
    else:
        lines = [
            f"{'sent the' if written else 'the'} values of {args.kind} {args.name} "
            f"{'to' if written else 'to send to'} {source}",
            *(f"  {path}: {_value(old)} -> {_value(new)}" for path, old, new in sent.values),
            *_named("studies this changes", sent.studies),
            *_named("finished runs this puts out of date", sent.runs),
        ]
        if not written:
            lines.append("nothing was written. --yes sends them")
    payload: dict[str, Canonicalisable] = {
        "kind": args.kind,
        "name": args.name,
        "source": source,
        "written": written,
        **sent.summary(),
    }
    return _print(args, project, payload, lines)


def _model_tidy(args: argparse.Namespace) -> int:
    project = _open(args)
    unused = project.models.unused()
    written = args.yes and bool(unused)
    if written:
        project.models.tidy(unused)
    lines = [f"{kind:<10} {name}" for kind, name in unused]
    count = f"{len(unused)} unused {'model' if len(unused) == 1 else 'models'}"
    if written:
        lines.append(f"deleted {count}")
    else:
        lines.append(count + ("; --yes deletes them" if unused else ""))
    payload: dict[str, Canonicalisable] = {
        "unused": [{"kind": kind, "name": name} for kind, name in unused],
        "written": written,
    }
    return _print(args, project, payload, lines)


def _model_take(args: argparse.Namespace) -> int:
    project = _open(args)
    taken = project.library.take(args.source, args.kind, args.name)
    payload: dict[str, Canonicalisable] = {
        "source": args.source,
        "kind": args.kind,
        "name": args.name,
        "taken_as": taken,
    }
    line = f"took {args.kind} {args.name} from {args.source} as {taken}"
    return _print(args, project, payload, [line])


def _model_save(args: argparse.Namespace) -> int:
    project = _open(args)
    written = project.library.save(args.kind, args.name, as_name=args.as_name, replace=args.replace)
    payload: dict[str, Canonicalisable] = {
        "kind": args.kind,
        "name": args.name,
        "saved_as": written.stem,
        "path": str(written),
    }
    return _print(args, project, payload, [f"saved {args.kind} {args.name} as {written}"])


def _source_words(model: LibraryModel) -> str:
    origin = model.origin
    return "" if origin is None else f": {origin.name} in {origin.library} has changed"


def _model_updates(args: argparse.Namespace) -> int:
    project = _open(args)
    newer, refused = project.library.updates()
    lines = [f"{model.kind:<10} {model.name}{_source_words(model)}" for model in newer]
    lines += _refused_lines(refused)
    payload: dict[str, Canonicalisable] = {
        "models": [model.summary() for model in newer],
        "refused": {**refused},
    }
    return _print(args, project, payload, lines or ["no update is offered"])


def _model_update(args: argparse.Namespace) -> int:
    project = _open(args)
    update = project.library.update(args.kind, args.name)
    written = args.yes and update is not None
    if written:
        project.library.take_update(args.kind, args.name)
    if update is None:
        lines = [f"no update is offered for {args.kind} {args.name}"]
    else:
        lines = [
            f"{'updated' if written else 'an update of'} {args.kind} {args.name} "
            f"to version {update.version} of its source"
        ]
        lines += [
            f"  {path}: {_value(here)} -> {_value(there)} ({_value(taken)} when taken)"
            for path, taken, here, there in update.rows
        ]
        if not written:
            lines.append("nothing was written. --yes takes every value listed")
    payload: dict[str, Canonicalisable] = {
        "kind": args.kind,
        "name": args.name,
        "update": None if update is None else update.summary(),
        "written": written,
    }
    return _print(args, project, payload, lines)


def _project_argument(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    parser.add_argument("project", type=Path, help="The project folder.")
    return parser


def _kind_argument(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    _project_argument(parser).add_argument("kind", choices=_KINDS, help="The model's kind.")
    return parser


def _model_arguments(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    _kind_argument(parser).add_argument("name", help="The model's name.")
    return parser


def register(subparsers: Subparsers) -> None:
    """Add the model subcommand."""
    model = subparsers.add_parser(
        # FR-50
        "model",
        help="List, fork, share and tidy the models of a project.",
    )
    actions = model.add_subparsers(dest="model_command", required=True, metavar="action")

    listing = _project_argument(
        _common(
            actions.add_parser(
                "list",
                help="List the models of the project, your own library and nanopnp.",
                description="List each model with its source: the project, your own library "
                "(user) or the models nanopnp ships (presets). A project's model shows what uses "
                "it. NANOPNP_LIBRARY names another folder for your library.",
            )
        )
    )
    listing.add_argument(
        "--source",
        choices=("project", *_LIBRARIES),
        default=None,
        help="List one source alone. The default is all three.",
    )
    listing.add_argument(
        "--unused", action="store_true", help="List the project's models that nothing uses."
    )
    listing.set_defaults(handler=_model_list, parser=listing)

    users = _model_arguments(
        _common(
            actions.add_parser(
                "users",
                help="Show what uses a model, what it is built on, and what an edit reaches.",
            )
        )
    )
    users.set_defaults(handler=_model_users)

    stale = _project_argument(
        _common(
            actions.add_parser(
                "stale",
                help="List the finished runs that are out of date, and what changed.",
                description="List each finished run whose models now give another case than "
                "the run recorded, with each value that changed. A sweep's points are listed "
                "under their study.",
            )
        )
    )
    stale.add_argument(
        "study", nargs="?", default=None, help="One study. The default is every study."
    )
    stale.set_defaults(handler=_model_stale)

    fork = _kind_argument(
        _common(
            actions.add_parser(
                "fork",
                help="Fork a model: a new one that follows it and holds only what it changes.",
            )
        )
    )
    fork.add_argument("source", help="The model to fork.")
    fork.add_argument("name", help="The fork's name.")
    fork.add_argument(
        "--study", default=None, help="A study that names the model, to name the fork instead."
    )
    fork.set_defaults(handler=_model_fork)

    send_back = _model_arguments(
        _common(
            actions.add_parser(
                "send-back",
                help="Show, or with --yes write, a fork's values into the model it follows.",
                description="List the values a fork holds, the studies that they change once sent, "
                "and the finished runs that they put out of date. With --yes move the values into "
                "the model that the fork follows. The fork then holds none and reads as before.",
            )
        )
    )
    send_back.add_argument("--yes", action="store_true", help="Write the values.")
    send_back.set_defaults(handler=_model_send_back)

    tidy = _project_argument(
        _common(
            actions.add_parser(
                "tidy", help="List, or with --yes delete, the project's models that nothing uses."
            )
        )
    )
    tidy.add_argument("--yes", action="store_true", help="Delete them.")
    tidy.set_defaults(handler=_model_tidy)

    take = _model_arguments(
        _common(
            actions.add_parser(
                "take",
                help="Copy a model of your library, or one nanopnp ships, into the project.",
                description="Copy a library's model into the project with its input files. Where "
                "the project holds a different model of its name, the copy takes the next free "
                "name, as <name>-2.",
            )
        )
    )
    take.add_argument(
        "--from",
        dest="source",
        choices=_LIBRARIES,
        required=True,
        help="Your own library (user), or the models nanopnp ships (presets).",
    )
    take.set_defaults(handler=_model_take)

    save = _model_arguments(
        _common(
            actions.add_parser(
                "save",
                help="Save a model of the project to your library.",
                description="Save a model to your own library with its input files, every value "
                "written whole. The library is made at the first save.",
            )
        )
    )
    save.add_argument(
        "--as",
        dest="as_name",
        metavar="NAME",
        default=None,
        help="Its name in the library. The default is the model's own.",
    )
    save.add_argument(
        "--replace", action="store_true", help="Replace the library's model of that name."
    )
    save.set_defaults(handler=_model_save)

    updates = _project_argument(
        _common(
            actions.add_parser(
                "updates", help="List the project's taken models whose source has changed since."
            )
        )
    )
    updates.set_defaults(handler=_model_updates)

    update = _model_arguments(
        _common(
            actions.add_parser(
                "update",
                help="Show, or with --yes take, what a taken model's source has changed.",
                description="List each value the source changed since the model was taken: the "
                "project's now, the source's now, and the value when taken. With --yes write the "
                "source's values. A value that only the project changed stays.",
            )
        )
    )
    update.add_argument("--yes", action="store_true", help="Take every value listed.")
    update.set_defaults(handler=_model_update)
