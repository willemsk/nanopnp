"""The run, stage, inspect, plot, export and reproduce commands."""

from __future__ import annotations

import argparse
import dataclasses
import importlib.util
import json
import os
from pathlib import Path
from typing import TYPE_CHECKING, cast

from nanopnp.cli.common import _common, _emit, _positive_int, _progress, _progress_flag
from nanopnp.cli.export import EXPORTS, FIELDS, export_artefact, refusal
from nanopnp.core.errors import (
    EXIT_OK,
    EXIT_USAGE,
    InvalidValueError,
    MissingFileError,
    UnknownNameError,
)
from nanopnp.io.artefact import CASE_SCHEMA

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable


def _run(args: argparse.Namespace) -> int:
    from nanopnp.api.case import Case
    from nanopnp.api.results import RunData
    from nanopnp.api.session import Session
    from nanopnp.api.trust import trust_summary
    from nanopnp.cli.reading import format_value, stage_line, trust_lines
    from nanopnp.io.store import Store

    progress = _progress(args)
    try:
        result = Session(Store(args.store), write=False).run(
            Case.load(args.case), upto=args.upto, on_stage=progress, on_solve=progress
        )
    finally:
        if progress is not None:
            progress.close()
    if args.run_dir is not None:
        # --run-dir moves the output files only, so it is applied after the walk, not fed into it.
        result = dataclasses.replace(result, directory=Path(args.run_dir))
    record = result.write()

    payload = result.record().document()
    lines = [f"run      {result.directory}", f"record   {record}"]
    lines += [stage_line(entry) for entry in result.stages]
    structure = result.artefacts.get("structure")
    notes = [] if structure is None else structure.summary.get("warnings", [])
    if notes:
        # A cached stage 1 does not log; its stored summary still carries what it went on despite.
        payload["warnings"] = notes
        lines += [f"warning  {line}" for line in notes]
    lines += [
        f"{name:<20} {format_value(value)}" for name, value in sorted(result.quantities.items())
    ]
    lines += [f"file     {path}" for path in result.files]
    if args.upto is None:
        trust = trust_summary(RunData.open(result.directory))
        payload["trust"] = trust.document()
        lines += trust_lines(trust)
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK


def _stage(args: argparse.Namespace) -> int:
    from nanopnp.api.session import Session
    from nanopnp.core.stages import descriptions

    if args.list:
        if args.export is not None:
            args.parser.error("--list writes no artefact. --export needs a stage and a case file.")
        # Answered from the registries alone: no stage module, NGSolve or netgen is imported.
        from nanopnp.pipeline.extension import walked

        described = (*descriptions(), *(stage.describe() for stage in walked().values()))
        payload: dict[str, Canonicalisable] = {
            "stages": [description.summary() for description in described]
        }
        lines = [
            f"{description.number:>2}  {description.name:<11} {description.title:<28} "
            f"{description.artefact_schema}"
            for description in described
        ]
        _emit(payload, lines, as_json=args.json)
        return EXIT_OK

    if args.name is None or args.case is None:
        # A usage error (exit 2): nothing was run.
        args.parser.error("Give a stage name and a case file, or --list.")
    if args.export is not None:
        # Refused before the walk, which may take a minute.
        why = refusal(args.name, args.export, args.field)
        if why is not None:
            args.parser.error(why)
    elif args.field != "charge":
        args.parser.error(f"--field {args.field} selects what --export writes. Give --export.")

    from nanopnp.api.case import Case
    from nanopnp.io.store import Store

    progress = _progress(args)
    try:
        result = Session(Store(args.store), write=False).run(
            Case.load(args.case),
            upto=args.name,
            only=args.only,
            on_stage=progress,
            on_solve=progress,
        )
    finally:
        if progress is not None:
            progress.close()
    artefact = result.artefacts[args.name]
    found: dict[str, Canonicalisable] = {
        "stage": args.name,
        "schema": artefact.schema,
        "hash": artefact.hash,
        "parameters": dict(artefact.parameters),
        "summary": dict(artefact.summary),
        "payload": {name: str(path) for name, path in sorted(artefact.payload.items())},
        "stages": [entry.summary() for entry in result.stages],
    }
    lines = [
        f"stage    {args.name}",
        f"schema   {artefact.schema}",
        f"hash     {artefact.hash}",
        *(f"payload  {name} {path}" for name, path in sorted(artefact.payload.items())),
    ]
    if args.export is not None:
        # After the walk, from the store: the export path reaches no artefact key.
        written = export_artefact(args.name, artefact, args.export, args.field)
        found["export"] = [str(path) for path in written]
        lines += [f"export   {path}" for path in written]
    _emit(found, lines, as_json=args.json)
    return EXIT_OK


def _export(args: argparse.Namespace) -> int:
    from nanopnp.api.results import RunData
    from nanopnp.io.store import Store

    store = Store(args.store) if args.store is not None else None
    data = RunData.open(args.run)
    written = data.export(args.out, store=store)
    shares = data.wall_current_shares(export=written[0].parent)
    payload: dict[str, Canonicalisable] = {
        "export": [str(path) for path in written],
        "wall_current_share": dict(shares),
    }
    lines = [f"export   {path}" for path in written]
    lines += [f"wall     {species} {share:.3g}" for species, share in shares.items()]
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK


def _json_record(target: Path) -> dict[str, Canonicalisable]:
    from nanopnp.core.hashing import decode_floats

    # Undo canonical's {"__f__": hex} float wrapper so the printed and --json values are
    # plain numbers.
    try:
        raw = decode_floats(json.loads(target.read_text(encoding="utf-8")))
    except ValueError as error:  # not UTF-8, not JSON, or a float that is no number
        raise InvalidValueError(f"The file is not JSON: {error}.", file=str(target)) from None
    if not isinstance(raw, dict):
        raise InvalidValueError(
            "The file holds no JSON object, so it is no record.", file=str(target)
        )
    return cast("dict[str, Canonicalisable]", raw)


def _inspect(args: argparse.Namespace) -> int:  # noqa: C901
    from nanopnp.api.results import RunData
    from nanopnp.api.session import Session
    from nanopnp.api.trust import trust_summary
    from nanopnp.cli import reading
    from nanopnp.io.artefact import SWEEP_SCHEMA
    from nanopnp.io.manifest import MANIFEST_FILENAME, MANIFEST_SCHEMA
    from nanopnp.io.runs import RUN_RECORD_FILENAME, RUN_SCHEMA, held_record
    from nanopnp.sweep.collect import DATASET_FILENAME, read_dataset

    if args.other is not None:
        for given in (args.target, args.other):
            if not (Path(given) / RUN_RECORD_FILENAME).is_file():
                args.parser.error(
                    f"Two targets are compared as runs, and {given} is not a run directory. "
                    f"It holds no {RUN_RECORD_FILENAME}."
                )
        if args.section is not None:
            args.parser.error("--section reads one run. Give one target.")
        payload, lines = reading.comparison(RunData.open(args.target), RunData.open(args.other))
        _emit(payload, lines, as_json=args.json)
        return EXIT_OK

    target = Path(args.target)
    if target.is_dir():
        for candidate in (MANIFEST_FILENAME, "meta.json", RUN_RECORD_FILENAME, DATASET_FILENAME):
            if (target / candidate).is_file():
                target = target / candidate
                break
        else:
            raise MissingFileError(
                f"{args.target} holds no {MANIFEST_FILENAME}, meta.json, {RUN_RECORD_FILENAME} or "
                f"{DATASET_FILENAME}. Give a run directory, a stored artefact directory, a sweep "
                "directory, or one of those files."
            )
        # A run of another version is listed from its record, which says which version wrote it.
        if (
            target.name == MANIFEST_FILENAME
            and target.with_name(RUN_RECORD_FILENAME).is_file()
            and held_record(target.parent) is None
        ):
            target = target.with_name(RUN_RECORD_FILENAME)
    if args.section is not None and args.section not in reading.SECTIONS:
        args.parser.error(
            f"--section {args.section!r} names no section of a run. Give one of "
            f"{', '.join(reading.SECTIONS)}."
        )
    document = _json_record(target)
    # A record of another schema, such as an older build's, is listed key by key (IF-02).
    expected = {
        MANIFEST_FILENAME: MANIFEST_SCHEMA,
        RUN_RECORD_FILENAME: RUN_SCHEMA,
        DATASET_FILENAME: SWEEP_SCHEMA,
    }.get(target.name)
    readable = expected is not None and document.get("schema") == expected
    is_run = (
        readable
        and target.name in (MANIFEST_FILENAME, RUN_RECORD_FILENAME)
        and target.with_name(RUN_RECORD_FILENAME).is_file()
        and held_record(target.parent) is not None
    )
    if args.section is not None and not is_run:
        args.parser.error(
            f"--section reads a run directory's manifest of this build. {target} is not one."
        )
    if args.json and args.section is None:
        # The record as written, whatever its reading would make of it (IF-02).
        _emit(document, [], as_json=True)
        return EXIT_OK

    if is_run:
        recorded = Session.read(
            target.parent,
            manifest=document if target.name == MANIFEST_FILENAME else None,
            record=document if target.name == RUN_RECORD_FILENAME else None,
        )
        if args.section == "trust":
            trust = trust_summary(RunData.open(target.parent))
            _emit({"trust": trust.document()}, reading.trust_lines(trust), as_json=args.json)
            return EXIT_OK
        if args.section is not None:
            group = recorded.manifest.document()[args.section]
            payload = cast("dict[str, Canonicalisable]", group)
            _emit(
                {args.section: payload},
                reading.section_lines(recorded, args.section),
                as_json=args.json,
            )
            return EXIT_OK
        lines = reading.run_lines(recorded)
        lines += reading.trust_lines(trust_summary(RunData.open(target.parent)))
    elif readable and target.name == DATASET_FILENAME:
        lines = reading.dataset_lines(target, read_dataset(target.parent))
    elif target.name == "meta.json":
        lines = reading.artefact_lines(target, document)
    else:
        lines = [f"{target}"]
        lines += [
            f"{key:<20} {json.dumps(value, default=str)}" for key, value in sorted(document.items())
        ]
    _emit(document, lines, as_json=args.json)
    return EXIT_OK


_FIGURE_SUFFIXES: tuple[str, ...] = (".png", ".svg", ".pdf")


def _plot_refusal(stage: str) -> str | None:
    from nanopnp.core.stages import FIGURE_FREE, describe, figure_target

    try:
        schema = describe(stage).artefact_schema
    except UnknownNameError as error:
        return str(error.args[0])
    if stage in FIGURE_FREE or figure_target(schema) is None:
        return f"stage {stage!r} declares no figure; it writes {schema}, which is not drawn"
    return None


def _is_region_file(path: Path) -> bool:
    from nanopnp.io.artefact import REGION_SCHEMA

    with path.open("rb") as handle:
        head = handle.read(4096).decode("utf-8", errors="replace")
    return any(line.strip() == f"schema: {REGION_SCHEMA}" for line in head.splitlines())


def _plot(args: argparse.Namespace) -> int:  # noqa: C901
    from nanopnp.core.stages import MissingExtraError
    from nanopnp.io.manifest import MANIFEST_FILENAME
    from nanopnp.io.runs import RUN_RECORD_FILENAME
    from nanopnp.sweep.collect import DATASET_FILENAME

    out = Path(args.out)
    if out.suffix.lower() not in _FIGURE_SUFFIXES:
        args.parser.error(
            f"--out {out} has the suffix {out.suffix or 'none'!r}. A figure is written as "
            f"{', '.join(_FIGURE_SUFFIXES)}."
        )
    if importlib.util.find_spec("matplotlib") is None:
        # Refused here, not by draw(): a case is drawn after its walk, which may be a long solve.
        raise MissingExtraError(
            "nanopnp plot needs the 'plot' extra: 'matplotlib' is not installed. Install the "
            "extras with `uv sync --all-extras`.",
            name="matplotlib",
        )
    target = Path(args.target)
    if target.name in (DATASET_FILENAME, RUN_RECORD_FILENAME, MANIFEST_FILENAME):
        target = target.parent
    if (target / DATASET_FILENAME).is_file():
        kind = "sweep"
        if args.stage is not None:
            args.parser.error(f"{target} is a sweep, drawn as one figure. Give no STAGE.")
    elif (target / RUN_RECORD_FILENAME).is_file():
        kind = "run"
    elif target.is_file() and _is_region_file(target):
        kind = "region"
        if args.stage is not None:
            args.parser.error(f"{target} is a region file, drawn as one figure. Give no STAGE.")
    elif target.is_file():
        kind = "case"
        if args.stage is None:
            args.parser.error(f"{target} is a case file. Name the STAGE whose figure to draw.")
    else:
        args.parser.error(
            f"{target} is neither a case file, a run directory nor a sweep directory."
        )
    stage = args.stage if args.stage is not None else "solve"
    if kind not in ("sweep", "region"):
        why = _plot_refusal(stage)
        if why is not None:
            args.parser.error(why)

    from nanopnp.core.stages import draw
    from nanopnp.io.store import Store, StoreError

    store = Store(args.store) if args.store is not None else None
    if kind == "sweep":
        from nanopnp.sweep.collect import read_dataset

        figure = draw(read_dataset(target))
    elif kind == "region":
        from nanopnp.io.artefact import RegionArtefact

        figure = draw(RegionArtefact(parameters={}, inputs={}, payload={"region": target}))
        stage = "region"
    elif kind == "run":
        from nanopnp.api.session import Session

        result = Session(store, write=False).open(target)
        if stage not in result.artefacts:
            if stage not in {record.name for record in result.stages}:
                args.parser.error(
                    f"The run in {target} did not walk the stage {stage!r}. It walked "
                    f"{', '.join(record.name for record in result.stages)}."
                )
            where = result.store.root if result.store is not None else None
            raise StoreError(
                f"The store at {where} no longer holds the {stage!r} artefact of the run in "
                f"{target}. Point --store at the store the run used, or run it again."
            )
        figure = result.figure(stage)
    else:
        from nanopnp.api.case import Case
        from nanopnp.api.session import Session

        figure = (
            Session(Store(args.store), write=False).run(Case.load(target), upto=stage).figure(stage)
        )
    if figure is None:
        args.parser.error(f"The stage {stage!r} declares no figure.")
        return EXIT_USAGE

    out.parent.mkdir(parents=True, exist_ok=True)
    # Not mkstemp: its file is private (0600), and a figure takes the user's umask.
    staged = out.with_name(f".{out.stem}.{os.getpid()}{out.suffix}")
    try:
        figure.savefig(staged)
        staged.replace(out)
    finally:
        staged.unlink(missing_ok=True)
    payload: dict[str, Canonicalisable] = {
        "target": str(target),
        "stage": None if kind == "sweep" else stage,
        "figure": str(out),
    }
    _emit(payload, [f"figure   {out}"], as_json=args.json)
    return EXIT_OK


def _reproduce(args: argparse.Namespace) -> int:
    from nanopnp.api.reproduce import reproduce
    from nanopnp.io.store import Store

    finding = reproduce(
        args.directory,
        store=Store(args.store) if args.store is not None else None,
        tolerance=args.tolerance,
        strict_environment=args.strict_environment,
        upto=args.upto,
    )
    payload = finding.summary()
    worst = finding.worst
    lines = [
        f"directory {finding.directory}",
        f"manifest  {finding.manifest_hash}",
        f"upto      {finding.upto or 'the whole run'}",
        f"compared  {len(finding.quantities)} quantities at rtol {finding.tolerance:g}",
        f"worst     {'none compared' if worst is None else f'{worst:.3e}'}",
        f"result    {'reproduced' if finding.reproduced else 'NOT reproduced'}",
    ]
    lines += [
        f"drift     {drift.path}: {drift.recorded!r} -> {drift.reproduced!r}"
        for drift in finding.drifts
    ]
    lines += [
        f"env       {item.key}: {item.recorded!r} -> {item.current!r}"
        for item in finding.environment
    ]
    _emit(payload, lines, as_json=args.json)
    return EXIT_OK if finding.reproduced else 1


def _register_run(subparsers: Subparsers) -> None:
    run = _common(subparsers.add_parser("run", help="Run a case file through the pipeline."))
    run.add_argument("case", type=Path, help=f"The case file (schema: {CASE_SCHEMA}).")
    run.add_argument("--store", type=Path, default=None, help="The root of the artefact store.")
    run.add_argument(
        "--run-dir",
        type=Path,
        default=None,
        help="The run directory itself. The record of an earlier run in it is written over.",
    )
    run.add_argument("--upto", default=None, help="Stop after this stage.")
    run.add_argument(
        "--threads",
        type=_positive_int,
        default=None,
        help="The count of worker threads for OpenMP and linear algebra.",
    )
    _progress_flag(run)
    run.set_defaults(handler=_run)


def _register_stage(subparsers: Subparsers) -> None:
    stage = _common(subparsers.add_parser("stage", help="List the registry, or run one stage."))
    stage.add_argument("name", nargs="?", default=None, help="The stage to run.")
    stage.add_argument("case", nargs="?", type=Path, default=None, help="The case file.")
    stage.add_argument("--list", action="store_true", help="List the registered stages and exit.")
    stage.add_argument("--store", type=Path, default=None, help="The root of the artefact store.")
    stage.add_argument(
        "--only",
        action="store_true",
        help="Compute nothing upstream. Abort and name what the store lacks.",
    )
    stage.add_argument(
        "--export",
        type=Path,
        default=None,
        metavar="PATH",
        help="Also write the stage's artefact here, in the format its suffix names. "
        + " ".join(
            f"The stage {name} writes {', '.join(suffixes)}." for name, suffixes in EXPORTS.items()
        )
        + " Lengths in the .pdb, .dcd, .dx, .ccp4, .mrc and .map files are in angstroms.",
    )
    stage.add_argument(
        "--field",
        choices=FIELDS,
        default="charge",
        help="What --export writes of the stage 'charge': its charge, or its solid fraction.",
    )
    _progress_flag(stage)
    stage.set_defaults(handler=_stage, parser=stage)


def _register_inspect(subparsers: Subparsers) -> None:
    inspect = _common(subparsers.add_parser("inspect", help="Read an artefact or a run back."))
    inspect.add_argument(
        "target",
        type=Path,
        help="A run directory, a sweep directory, a stored artefact directory, or a record.",
    )
    inspect.add_argument(
        "other",
        type=Path,
        nargs="?",
        default=None,
        help="A second run directory, compared with the first.",
    )
    inspect.add_argument(
        "--section",
        default=None,
        metavar="GROUP",
        help="Print one group of a run's manifest (inputs, solver, deviations, ...), its case, or "
        "how far to trust it (trust).",
    )
    inspect.set_defaults(handler=_inspect, parser=inspect)


def _register_plot(subparsers: Subparsers) -> None:
    plot = _common(
        subparsers.add_parser(
            "plot",
            help="Draw a stage's figure to a file.",
            description="Draw the figure of a stage to a PNG, SVG or PDF file. The stage is of "
            "a case file, of a completed run, or of a sweep's collected dataset. This needs the "
            "'plot' extra.",
        )
    )
    plot.add_argument(
        "target", type=Path, help="A case file, a run directory, or a sweep directory."
    )
    plot.add_argument(
        "stage",
        nargs="?",
        default=None,
        help="The stage whose figure to draw. A case file needs one. A run takes 'solve' by "
        "default, and a sweep takes none.",
    )
    plot.add_argument(
        "--out",
        type=Path,
        required=True,
        metavar="PATH",
        help=f"The figure file. Its suffix names the format: {', '.join(_FIGURE_SUFFIXES)}.",
    )
    plot.add_argument(
        "--store",
        type=Path,
        default=None,
        help="The root of the artefact store. For a run, it overrides the one its record names.",
    )
    plot.set_defaults(handler=_plot, parser=plot)


def _register_export(subparsers: Subparsers) -> None:
    export = _common(
        subparsers.add_parser(
            "export",
            help="Export a finished run's fields, its case file and its own correction files.",
            description="Write a finished run's solved fields, restored from the store, as XDMF "
            "with HDF5 data. Or write them as VTK's .vtu, with a .json beside it for a "
            "third-order field. Copy its case file and its own correction files beside them.",
        )
    )
    export.add_argument("run", type=Path, help="The run directory.")
    export.add_argument(
        "--out",
        type=Path,
        default=None,
        metavar="DIR",
        help="The folder to write into. The default is the run directory's 'export' folder.",
    )
    export.add_argument(
        "--store",
        type=Path,
        default=None,
        help="The root of the artefact store. It overrides the one the run record names.",
    )
    export.set_defaults(handler=_export)


def _register_reproduce(subparsers: Subparsers) -> None:
    check = _common(
        subparsers.add_parser(
            "reproduce",
            # QR-08
            help="Run an archived run again.",
            description="Run an archived run again in a fresh store and compare its quantities "
            "with the recorded ones. A run fails to reproduce when an input file changed. It "
            "also fails when the libraries or the platform moved the numbers past the "
            "tolerance, or when the store served a stale artefact. It solves in a fresh store, "
            "so no recorded artefact is reused. The store is a scratch one unless --store "
            "names a store that does not hold the run.",
        )
    )
    check.add_argument("directory", type=Path, help="The run directory to reproduce.")
    check.add_argument("--store", type=Path, default=None, help="The store to reproduce into.")
    check.add_argument(
        "--tolerance",
        type=float,
        default=None,
        help="The relative agreement that every scalar must reach.",
    )
    check.add_argument(
        "--strict-environment",
        action="store_true",
        help="Treat a library, interpreter or platform difference as a failure.",
    )
    check.add_argument(
        "--upto",
        default=None,
        metavar="STAGE",
        help="Reproduce only up to this stage, which the record must have reached.",
    )
    check.set_defaults(handler=_reproduce)


def register(subparsers: Subparsers) -> None:
    """Add the run, stage, inspect, plot, export and reproduce subcommands."""
    _register_run(subparsers)
    _register_stage(subparsers)
    _register_inspect(subparsers)
    _register_plot(subparsers)
    _register_export(subparsers)
    _register_reproduce(subparsers)
