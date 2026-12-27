"""The gui, project, store and env commands."""

from __future__ import annotations

import argparse
import importlib.util
import os
import platform
import webbrowser
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING

from nanopnp.cli.common import _common, _emit, _refuse
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.paths import (
    CONFIG_VARIABLE,
    CORRECTIONS_DIR,
    DATA_DIR,
    GEOMETRY_DIR,
    LIBRARY_VARIABLE,
    LICENCE_NOTICE,
    OPM_SERVER_VARIABLE,
    REFERENCE_DATA_VARIABLE,
    STORE_ROOT_VARIABLE,
    STRUCTURE_SERVER_VARIABLE,
    config_root,
    last_project,
    library_root,
    opm_server,
    reference_data_root,
    remember_project,
    store_root,
    structure_server,
)
from nanopnp.core.public import __version__

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.api.project import Project
    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable


def _environment() -> dict[str, Canonicalisable]:
    reference = reference_data_root()
    return {
        "version": __version__,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "data": str(DATA_DIR),
        "corrections": str(CORRECTIONS_DIR),
        "geometry": str(GEOMETRY_DIR),
        "store": str(Path(store_root()).resolve()),
        STORE_ROOT_VARIABLE: os.environ.get(STORE_ROOT_VARIABLE),
        "config": str(config_root()),
        CONFIG_VARIABLE: os.environ.get(CONFIG_VARIABLE),
        "library": str(library_root()),
        LIBRARY_VARIABLE: os.environ.get(LIBRARY_VARIABLE),
        "reference_data": str(reference) if reference is not None else None,
        REFERENCE_DATA_VARIABLE: os.environ.get(REFERENCE_DATA_VARIABLE),
        "structure_server": structure_server(),
        STRUCTURE_SERVER_VARIABLE: os.environ.get(STRUCTURE_SERVER_VARIABLE),
        "opm_server": opm_server(),
        OPM_SERVER_VARIABLE: os.environ.get(OPM_SERVER_VARIABLE),
        # CON-11: the default solver, UMFPACK, is GPL-2+ and ships inside the NGSolve wheel.
        "licence": "GPL-2+",
        "licence_notice": str(LICENCE_NOTICE),
    }


def _extensions() -> tuple[list[Canonicalisable], list[str], Exception | None]:
    # Imported here: `import nanopnp.cli` imports no module the exit-code table names.
    from nanopnp.core import extensions

    try:
        extensions.load()
    except extensions.ExtensionLoadError as error:
        failed: Exception | None = error
    else:
        failed = None
    made = extensions.registrations()
    terms: dict[str, tuple[tuple[str, str, str], ...]] = {}
    if made and failed is None:
        from nanopnp.pipeline.checks import registered_terms

        terms = registered_terms()
    packages: dict[tuple[str, str], list[Canonicalisable]] = {}
    lines: list[str] = []
    for each in made:
        entry: dict[str, Canonicalisable] = {
            "kind": each.kind,
            "name": each.name,
            "entry_point": each.entry_point,
            "digest": each.digest,
        }
        if each.kind == "model" and each.name in terms:
            entry["unverified"] = [name for name, _, case in terms[each.name] if not case]
        if each.kind == "term" and failed is None:
            from nanopnp.physics.registry import TERMS

            entry["unverified"] = [] if TERMS.get(each.name).verified_by else [each.name]
        packages.setdefault((each.package, each.version), []).append(entry)
        lines.append(f"extension {each.package} {each.version}: {each.kind} {each.name}")
    payload: list[Canonicalisable] = [
        {"package": package, "version": version, "registrations": registrations}
        for (package, version), registrations in packages.items()
    ]
    return payload, lines, failed


def _env(args: argparse.Namespace) -> int:
    found = _environment()
    installed, installed_lines, failed = _extensions()
    found["extensions"] = installed
    lines = [
        f"nanopnp   {found['version']}",
        f"python    {found['python']} on {found['platform']}",
        f"data      {found['data']}",
        f"store     {found['store']} "
        f"({STORE_ROOT_VARIABLE}={found[STORE_ROOT_VARIABLE] or 'unset'})",
        f"config    {found['config']} ({CONFIG_VARIABLE}={found[CONFIG_VARIABLE] or 'unset'})",
        f"library   {found['library']} ({LIBRARY_VARIABLE}={found[LIBRARY_VARIABLE] or 'unset'})",
        f"reference {found['reference_data'] or 'none'} "
        f"({REFERENCE_DATA_VARIABLE}={found[REFERENCE_DATA_VARIABLE] or 'unset'})",
        f"fetch     {found['structure_server']} "
        f"({STRUCTURE_SERVER_VARIABLE}={found[STRUCTURE_SERVER_VARIABLE] or 'unset'})",
        f"opm       {found['opm_server']} "
        f"({OPM_SERVER_VARIABLE}={found[OPM_SERVER_VARIABLE] or 'unset'})",
        f"licence   this installation is used under {found['licence']}: its default linear "
        "solver, UMFPACK, is GPL-2+ (the library is BSD-3-Clause); "
        f"see {found['licence_notice']}",
        *installed_lines,
    ]
    _emit(found, lines, as_json=bool(getattr(args, "json", False)))
    if failed is not None:
        raise failed
    return EXIT_OK


def _project_to_open(args: argparse.Namespace, *, open_last: bool = True) -> Path | None:
    from nanopnp.api.project import Project
    from nanopnp.io.project import PROJECT_FILENAME

    folder: Path | None = args.project
    if folder is None:
        return last_project() if open_last else None
    if folder.is_file():
        if folder.name == PROJECT_FILENAME:
            _refuse(args, f"{folder} is a project file. Give its folder, {folder.parent}.")
        if folder.suffix in {".yaml", ".yml"}:
            _refuse(
                args,
                f"{folder} is a case file, not a project folder. Import it with "
                f"`nanopnp project import {folder} <project folder>`.",
            )
        _refuse(args, f"{folder} is a file, not a project folder.")
    # Asked before the project is made: a page that was never built then leaves no folder behind.
    importlib.import_module("nanopnp.gui.workbench.app").require_built()
    if (folder / PROJECT_FILENAME).is_file():
        project = Project.open(folder)
    else:
        project = Project.create(folder)
    remember_project(project.root)
    return project.root


def _gui(args: argparse.Namespace) -> int:
    from nanopnp.core import extensions
    from nanopnp.core.stages import MissingExtraError

    # Before the server starts, so that a refused extension stops the command, not a page.
    extensions.load()

    for package in ("fastapi", "uvicorn", "python_multipart"):
        if importlib.util.find_spec(package) is None:
            raise MissingExtraError(
                f"nanopnp gui needs the 'gui' extra: {package!r} is not installed. Install the "
                "extras with `uv sync --all-extras`.",
                name=package,
            )
    given = (args.state, args.project) != (None, None)
    if args.selftest:
        if given or args.dev or args.port or args.detach or args.stop:
            _refuse(
                args, "--selftest takes no project, --state, --port, --dev, --detach or --stop."
            )
        # Named by string, as the server is.
        selftest = importlib.import_module("nanopnp.gui.web.selftest")
        exercised: dict[str, str] = selftest.exercise_payloads()
        notice: str = selftest.notice_line()
        report: dict[str, Canonicalisable] = {**exercised, "licence notice": notice}
        _emit(
            report,
            [*(f"exercised {line}" for line in exercised.values()), notice],
            as_json=bool(getattr(args, "json", False)),
        )
        return EXIT_OK
    # Named by string: gui sits above cli in the layer order, so an import would point upward.
    background = importlib.import_module("nanopnp.gui.web.background")
    if args.stop:
        if given or args.dev or args.port or args.detach:
            _refuse(args, "--stop takes no project, --state, --port, --dev or --detach.")
        return _stop_background(args, background)
    if args.detach and args.dev:
        _refuse(args, "--detach takes no --dev: a background server does not reload.")
    detached = os.environ.pop(background.DETACHED_VARIABLE, "") == "1"
    if not detached:
        opened = _open_background(args, background, given=given)
        if opened is not None:
            return opened
    server = importlib.import_module("nanopnp.gui.web.server")
    # The solved states, the browser tests' alone, are admitted though not listed.
    admitted = (*server.STATES, server.SOLVED, server.SHARED)
    if args.state is not None and args.state not in admitted:
        _refuse(args, f"--state {args.state!r}: the states are {', '.join(server.STATES)}.")
    if args.project is not None and args.state is not None:
        _refuse(args, "Give a project folder or --state, not both.")
    project = (
        None
        if args.state is not None
        else _project_to_open(args, open_last=server.open_last_project())
    )
    if args.detach:
        importlib.import_module("nanopnp.gui.workbench.app").require_built()
        arguments = [
            *([] if project is None else [str(project)]),
            *([] if args.state is None else ["--state", args.state]),
            *(["--port", str(args.port)] if args.port else []),
        ]
        launched = background.start(arguments, server.READY.match)
        return _opened_background(args, launched.url, launched.pid, launched.log, started=True)
    served: int = server.serve(
        project=project,
        state=args.state,
        port=args.port,
        no_browser=args.no_browser,
        dev=args.dev,
        as_json=bool(getattr(args, "json", False)),
        detached=detached,
    )
    return served


def _open_background(
    args: argparse.Namespace, background: ModuleType, *, given: bool
) -> int | None:
    found = background.find()
    if found is None:
        return None
    running = found.running
    address = running.url.partition("/?")[0]
    if not found.answers:
        _refuse(
            args,
            f"A background server runs at {address}, process {running.pid}, but does not "
            "answer. `nanopnp gui --stop` ends it before another starts.",
        )
    if given or args.dev or args.port:
        _refuse(
            args,
            f"A background server runs at {address}: `nanopnp gui` opens it, and "
            "`nanopnp gui --stop` ends it before another starts.",
        )
    return _opened_background(args, running.url, running.pid, running.log, started=False)


def _opened_background(
    args: argparse.Namespace, url: str, pid: int, log: str, *, started: bool
) -> int:
    payload: dict[str, Canonicalisable] = {
        "ready": url,
        "pid": pid,
        "log": log,
        "background": "started" if started else "found",
    }
    told = (
        f"started the background server, process {pid}; its log is {log}"
        if started
        else f"opened the background server already running, process {pid}"
    )
    lines = [
        f"nanopnp-gui ready {url}",
        f"{told}. `nanopnp gui` opens it again, and `nanopnp gui --stop` ends it.",
    ]
    _emit(payload, lines, as_json=_as_json(args))
    if not args.no_browser:
        webbrowser.open(url)
    return EXIT_OK


def _stop_background(args: argparse.Namespace, background: ModuleType) -> int:
    found = background.find()
    if found is None:
        payload: dict[str, Canonicalisable] = {"stopped": None}
        _emit(payload, ["no background server runs"], as_json=_as_json(args))
        return EXIT_OK
    running = found.running
    address = running.url.partition("/?")[0]
    outcome: str = background.stop(running)
    payload = {
        "stopped": address,
        "pid": running.pid,
        "of_itself": outcome == "stopped",
        "outcome": outcome,
    }
    wait = f"{background.STOP_WAIT_S:.0f} s"
    lines = {
        "stopped": f"stopped the background server at {address}, process {running.pid}, and its "
        "runs",
        "ended": f"ended the background server at {address}, process {running.pid}, which did "
        f"not stop within {wait}: a run it started may still be running",
        "left": f"process {running.pid}, which the record of the background server at {address} "
        f"names, did not stop within {wait}, and neither its start time nor the record's token "
        "shows it to be the server's: it was left running, and the record removed",
    }
    _emit(payload, [lines[outcome]], as_json=_as_json(args))
    return EXIT_OK


def _open_or_create(folder: Path) -> Project:
    from nanopnp.api.project import Project
    from nanopnp.io.project import PROJECT_FILENAME

    if (folder / PROJECT_FILENAME).is_file():
        return Project.open(folder)
    return Project.create(folder)


def _project_new(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    project = Project.create(args.folder, args.name)
    payload: dict[str, Canonicalisable] = {"project": str(project.root), "name": project.name}
    _emit(payload, [f"created project {project.name!r} in {project.root}"], as_json=_as_json(args))
    return EXIT_OK


def _project_import(args: argparse.Namespace) -> int:
    from nanopnp.api.case import Case

    case = Case.load(args.case)
    project = _open_or_create(args.project)
    study = project.import_case(case, args.name, link=args.link)
    payload: dict[str, Canonicalisable] = {
        "project": str(project.root),
        "study": study,
        "linked": [str(path) for path in project.inputs.linked()],
    }
    lines = [f"imported {args.case} as study {study!r} in {project.root}"]
    lines += [f"  linked, not copied: {path}" for path in project.inputs.linked()]
    _emit(payload, lines, as_json=_as_json(args))
    return EXIT_OK


def _project_embed(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    project = Project.open(args.project)
    embedded = project.inputs.embed(args.input)
    payload: dict[str, Canonicalisable] = {"project": str(project.root), "input": str(embedded)}
    _emit(payload, [f"embedded {args.input} as {embedded}"], as_json=_as_json(args))
    return EXIT_OK


def _project_fetch(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project
    from nanopnp.core.hashing import file_hash
    from nanopnp.structure.fetch import OPM_CITE

    project = Project.open(args.project)
    fetched = project.inputs.fetch(
        args.pdb_id, form=args.format, assembly=args.assembly, source=args.source
    )
    digest = file_hash(fetched)
    payload: dict[str, Canonicalisable] = {
        "id": args.pdb_id.upper(),
        "path": str(fetched),
        "sha256": digest,
    }
    lines = [f"fetched {args.pdb_id.upper()} as {fetched}, SHA-256 {digest}"]
    if args.source == "opm":
        payload["cite"] = OPM_CITE
        lines.append(OPM_CITE)
    _emit(payload, lines, as_json=_as_json(args))
    return EXIT_OK


def _project_export(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    project = Project.open(args.project)
    target = project.export(args.destination, store=args.with_store)
    payload: dict[str, Canonicalisable] = {"project": str(project.root), "export": str(target)}
    _emit(payload, [f"exported {project.root} to {target}"], as_json=_as_json(args))
    return EXIT_OK


def _project_adopt_runs(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    adopted = Project.open(args.project).runs.adopt()
    payload: dict[str, Canonicalisable] = {
        "moved": [str(run) for run in adopted.moved],
        "without_results": [str(run) for run in adopted.without_results],
        "skipped": [str(run) for run in adopted.skipped],
    }
    lines = [f"moved {run}" for run in adopted.moved]
    lines += [
        f"its results are gone from the store. Run the sweep again to rebuild them: {run}"
        for run in adopted.without_results
    ]
    lines += [f"left, because the project already holds this run: {run}" for run in adopted.skipped]
    _emit(payload, lines or ["no run to move"], as_json=_as_json(args))
    return EXIT_OK


def _store_prune(args: argparse.Namespace) -> int:
    from nanopnp.io.store import Store

    store = Store(args.store if args.store is not None else store_root())
    entries = store.stale()
    total = sum(entry.size_bytes for entry in entries)
    size = _size(total)
    if args.remove:
        scratch = store.usage().scratch_bytes
        removed = store.remove(entries)
        freed = max(0, scratch - store.usage().scratch_bytes)
        payload: dict[str, Canonicalisable] = {
            "removed": removed,
            "bytes": total,
            "scratch_bytes": freed,
        }
        lines = [f"removed {removed} stale entries ({size}) from {store.root}"]
        if freed:
            lines.append(f"removed {_size(freed)} of scratch files that killed runs left")
    else:
        scratch = store.usage().scratch_bytes
        payload = {
            "stale": [
                {"schema": entry.schema, "hash": entry.hash, "bytes": entry.size_bytes}
                for entry in entries
            ],
            "count": len(entries),
            "bytes": total,
            "scratch_bytes": scratch,
        }
        lines = [
            f"{entry.schema}  {entry.hash[:12]}  {_size(entry.size_bytes)}" for entry in entries
        ]
        lines.append(
            f"{len(entries)} stale entries ({size}) in {store.root}"
            + ("; --remove deletes them" if entries else "")
        )
        if scratch:
            lines.append(
                f"{_size(scratch)} of scratch files; --remove deletes those that killed runs left"
            )
    _emit(payload, lines, as_json=_as_json(args))
    return EXIT_OK


def _size(count: int) -> str:
    value = float(count)
    for unit in ("B", "kB", "MB", "GB"):
        if value < 1000.0 or unit == "GB":
            return f"{value:.0f} {unit}" if unit == "B" else f"{value:.1f} {unit}"
        value /= 1000.0
    raise AssertionError("unreachable")  # pragma: no cover


def _project_figure(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    project = Project.open(args.project)
    saved = project.results.export_figure(
        args.group, args.out, width_mm=args.width_mm, dpi=args.dpi, positive=args.positive
    )
    payload: dict[str, Canonicalisable] = {"project": str(project.root), "figure": str(saved)}
    _emit(payload, [f"saved the figure of {args.group} as {saved}"], as_json=_as_json(args))
    return EXIT_OK


def _project_data(args: argparse.Namespace) -> int:
    from nanopnp.api.project import Project

    project = Project.open(args.project)
    saved = project.results.export_data(args.group, args.out)
    payload: dict[str, Canonicalisable] = {"project": str(project.root), "data": str(saved)}
    _emit(payload, [f"saved the numbers of {args.group} as {saved}"], as_json=_as_json(args))
    return EXIT_OK


def _as_json(args: argparse.Namespace) -> bool:
    return bool(getattr(args, "json", False))


def _register_project(subparsers: Subparsers) -> None:
    project = subparsers.add_parser(
        # FR-32
        "project",
        help="Create, fill, copy out or pack a project folder.",
    )
    actions = project.add_subparsers(dest="project_command", required=True, metavar="action")

    new = _common(actions.add_parser("new", help="Create a project in a missing or empty folder."))
    new.add_argument("folder", type=Path, help="The folder to create the project in.")
    new.add_argument(
        "--name", default=None, help="The project's name. The default is the folder's."
    )
    new.set_defaults(handler=_project_new)

    imported = _common(
        actions.add_parser(
            "import",
            help="Import a case file as a study and the models it is made of.",
            description="Import a case file into a project. The project is created in a missing "
            "or empty folder. Each input file is copied into the project's inputs/ folder, or "
            "with --link is left where it lies.",
        )
    )
    imported.add_argument("case", type=Path, help="The case file.")
    imported.add_argument("project", type=Path, help="The project folder.")
    imported.add_argument("--link", action="store_true", help="Leave the inputs where they lie.")
    imported.add_argument(
        "--name", default=None, help="The study's name. The default is the case's."
    )
    imported.set_defaults(handler=_project_import)

    embed = _common(actions.add_parser("embed", help="Copy a linked input into the project."))
    embed.add_argument("project", type=Path, help="The project folder.")
    embed.add_argument("input", type=Path, help="The linked input file.")
    embed.set_defaults(handler=_project_embed)

    fetch = _common(
        actions.add_parser(
            "fetch",
            help="Download a structure by its PDB ID into the project's inputs.",
            description="Download an entry into the project's inputs/ folder and print its path "
            "and SHA-256. The entry comes from the RCSB databank as deposited, or with "
            "--assembly as a biological assembly. With --source opm it comes from the OPM "
            "database, which places a membrane protein in its membrane. The membrane's centre is "
            "then at z = 0 and its normal lies along z. "
            "NANOPNP_STRUCTURE_SERVER and NANOPNP_OPM_SERVER name other servers.",
        )
    )
    fetch.add_argument("project", type=Path, help="The project folder.")
    fetch.add_argument("pdb_id", help="The entry's PDB ID: a digit then three letters or digits.")
    fetch.add_argument(
        "--source",
        choices=("rcsb", "opm"),
        default="rcsb",
        help="The database: rcsb, the default, or opm.",
    )
    fetch.add_argument(
        "--assembly",
        type=int,
        default=None,
        metavar="K",
        help="The number of a biological assembly, from 1. RCSB alone holds these.",
    )
    fetch.add_argument(
        "--format",
        choices=("cif", "pdb"),
        default=None,
        help="The file's format. The default is cif from RCSB and pdb from OPM.",
    )
    fetch.set_defaults(handler=_project_fetch)

    export = _common(
        actions.add_parser("export", help="Write a portable copy of the project's readable files.")
    )
    export.add_argument("project", type=Path, help="The project folder.")
    export.add_argument("destination", type=Path, help="A missing or empty folder.")
    export.add_argument(
        "--with-store", action="store_true", help="Copy the artefact store in as well."
    )
    export.set_defaults(handler=_project_export)

    adopt = _common(
        actions.add_parser(
            "adopt-runs",
            help="Move the runs an earlier parallel sweep left in the store into the project.",
            description="Earlier versions saved the runs of a parallel sweep in store/runs, "
            "where the project does not list or export them. Move them into runs/ and correct "
            "the sweeps and results that name them. A run the project already holds is left.",
        )
    )
    adopt.add_argument("project", type=Path, help="The project folder.")
    adopt.set_defaults(handler=_project_adopt_runs)

    figure = _common(
        actions.add_parser(
            "figure",
            help="Save a plot group of the results as a figure for a paper.",
            description="Draw a plot group of the project's results and save it as PDF, SVG or "
            "PNG, by the suffix of --out, on white. Each run it draws is named in the file's "
            "metadata. The width and the resolution default to the group's own.",
        )
    )
    figure.add_argument("project", type=Path, help="The project folder.")
    figure.add_argument("group", help="The plot group's id.")
    figure.add_argument("--out", type=Path, required=True, help="The file: .pdf, .svg or .png.")
    figure.add_argument(
        "--width-mm", type=float, choices=(85.0, 175.0), default=None, help="85 or 175 mm."
    )
    figure.add_argument(
        "--dpi", type=int, choices=(300, 600), default=None, help="A PNG's resolution."
    )
    figure.add_argument(
        "--positive",
        choices=("blue", "red"),
        default="blue",
        help="The colour of a positive value on a map that crosses zero (default: blue).",
    )
    figure.set_defaults(handler=_project_figure)

    data = _common(
        actions.add_parser(
            "data",
            help="Save a plot group's numbers in SI.",
            description="Save the numbers a plot group draws, in SI under their stored keys. The "
            "suffix of --out chooses the format: a plot as .csv or .npz, a map as .npz or as "
            ".vtu on its run's own nodes. Each run is named in the file.",
        )
    )
    data.add_argument("project", type=Path, help="The project folder.")
    data.add_argument("group", help="The plot group's id.")
    data.add_argument("--out", type=Path, required=True, help="The file: .csv, .npz or .vtu.")
    data.set_defaults(handler=_project_data)


def _register_store(subparsers: Subparsers) -> None:
    store = subparsers.add_parser("store", help="Look after the artefact store.")
    actions = store.add_subparsers(dest="store_command", required=True, metavar="action")
    prune = _common(
        actions.add_parser(
            "prune",
            help="List, or with --remove delete, the entries of an older schema version.",
            description="List the stored artefacts written under an older version of a schema "
            "this release writes, with their count and total size. An entry of a newer version "
            "is kept, because a newer release can share the store.",
        )
    )
    prune.add_argument(
        "--store", type=Path, default=None, help="The store. The default is $NANOPNP_STORE."
    )
    prune.add_argument("--remove", action="store_true", help="Delete them.")
    prune.set_defaults(handler=_store_prune)


def register(subparsers: Subparsers) -> None:
    """Add the gui and env subcommands."""
    gui = _common(
        subparsers.add_parser(
            "gui",
            help="Serve the browser workbench on 127.0.0.1. This needs the 'gui' extra.",
            description="Serve the workbench on 127.0.0.1. The server prints one line, "
            "'nanopnp-gui ready <url>' (with --json, {\"ready\": <url>}), and stops when its "
            "standard input closes or on SIGINT or SIGTERM.",
        )
    )
    gui.add_argument(
        "project",
        nargs="?",
        type=Path,
        default=None,
        help="A project folder to open, or a missing or empty folder to create one in. With "
        "none, the workbench opens the project opened last.",
    )
    gui.add_argument("--state", default=None, help="A fixture state in place of a case.")
    gui.add_argument("--port", type=int, default=0, help="The port. 0 picks a free one.")
    gui.add_argument(
        "--no-browser", action="store_true", help="Print the address, and open nothing."
    )
    gui.add_argument(
        "--dev", action="store_true", help="Reload on a change to the workbench's source."
    )
    gui.add_argument(
        "--detach",
        action="store_true",
        help="Start the server in the background and return once it is ready. Closing the "
        "terminal leaves it running. `nanopnp gui` then opens it, and `nanopnp gui --stop` ends "
        "it. Another computer reaches it through a forwarded port, such as "
        "`ssh -L <port>:localhost:<port>` to a server started with --port <port>.",
    )
    gui.add_argument(
        "--stop",
        action="store_true",
        help="Stop the background server and its runs, as an interrupt does.",
    )
    gui.add_argument(
        "--selftest",
        action="store_true",
        help="Exercise each compiled payload and the built workbench once, then exit.",
    )
    gui.set_defaults(handler=_gui, parser=gui)

    _register_project(subparsers)
    _register_store(subparsers)

    env = _common(subparsers.add_parser("env", help="Report the environment and data locations."))
    env.set_defaults(handler=_env)
