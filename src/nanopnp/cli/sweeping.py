"""The sweep command with its actions, and the mesh-error command over a sweep."""

from __future__ import annotations

import argparse
import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import yaml

from nanopnp.cli.common import _common, _emit, _positive_int
from nanopnp.core.errors import EXIT_OK, listed, worded

if TYPE_CHECKING:  # pragma: no cover - annotations only
    from collections.abc import Mapping

    from nanopnp.cli.common import Subparsers
    from nanopnp.core.hashing import Canonicalisable
    from nanopnp.io.artefact import SweepArtefact
    from nanopnp.io.store import Store
    from nanopnp.sweep.forecast import Forecast
    from nanopnp.sweep.plan import SweepPlan


def _sweep(args: argparse.Namespace) -> int:
    from nanopnp.io.store import Store
    from nanopnp.sweep.estimate import duration, estimate, store_times, words
    from nanopnp.sweep.forecast import forecast
    from nanopnp.sweep.plan import plan_from_document, read_plan, write_plan

    if args.action == "run":
        _refuse_unread_options(args, args.parser)
    if args.action == "collect":
        # The members' records beside the plan hold all that a dataset needs: no store is read.
        return _sweep_collect(args, read_plan(args.plan), Path(args.plan).parent)
    store = Store(args.store, runs=getattr(args, "runs", None))
    if args.action == "plan":
        plan = plan_from_document(args.document, check_meshes=not args.no_mesh_check, store=store)
        if args.directory is None:
            directory = store.sweep_directory(plan.name, plan.hash)
        else:
            # Where the plan and member records go; a directory holding a different
            # plan is refused, not overwritten.
            directory = Path(args.directory)
            _refuse_another_plan(directory, plan.hash)
        path = write_plan(plan, directory)
        # The forecast is advisory: a failure to key the points must not fail the plan.
        rebuilds: Forecast | None
        unavailable: str | None = None
        workers = plan.workers or 1
        timed: dict[str, Canonicalisable] | None = None
        try:
            rebuilds = forecast(plan, store=store)
            sweeps = store.sweep_directory(plan.name, plan.hash).parent
            times = store_times(
                [*sorted(sweeps.glob("*")), directory], plan, runs=store.root / "runs"
            )
            found = estimate(plan, rebuilds, times, workers=workers)
        except Exception as error:
            rebuilds = None
            unavailable = str(error)
            rebuild_lines = [f"forecast  unavailable: {error}"]
        else:
            rebuild_lines = [f"forecast  {line}" for line in rebuilds.warnings()]
            sentence = words(found, at="workers", of="this base case")
            rebuild_lines.append(f"estimate {sentence}")
            if found.seconds is None and not found.runs:
                # A base case that asks for a sweep's own output is refused a run by itself.
                rebuild_lines.append("         'nanopnp sweep run --wave 0' on this plan gives one")
            elif found.longest_seconds:
                longest = duration(found.longest_seconds)
                about = longest if longest.startswith("under") else f"about {longest}"
                rebuild_lines.append(f"         the longest point takes {about}")
            timed = {
                "sentence": sentence,
                "seconds": found.seconds,
                "longest_seconds": found.longest_seconds,
                "solves": found.solves,
                "untimed": list(found.untimed),
            }
        axes = _axes(plan)
        payload: dict[str, Canonicalisable] = {
            "plan": str(path),
            "directory": str(directory),
            "hash": plan.hash,
            "points": len(plan.points),
            "waves": [list(span) for span in plan.waves()],
            "axes": axes,
            "workers": workers,
            "meshes": {"checked": len(plan.wall_distance), "left": plan.meshes_left},
            "warnings": list(plan.warnings),
            "forecast": None if rebuilds is None else rebuilds.summary(),
            "forecast_unavailable": unavailable,
            "estimate": timed,
        }
        lines = [
            f"plan     {path}",
            f"hash     {plan.hash}",
            f"points   {len(plan.points)} in {len(plan.waves())} wave(s)",
        ]
        lines += [f"axis     {_axis_line(axis)}" for axis in axes]
        # Contiguous index range per wave: a job array is two shell lines over these
        # (CON-07 forbids a scheduler library).
        lines += [
            f"wave {wave:>3}  --index {first}..{last - 1}  ({last - first} point(s))"
            for wave, (first, last) in enumerate(plan.waves())
        ]
        if plan.wall_distance or plan.meshes_left:
            many = plan.meshes_left
            left = f", {many} left to {'its first point' if many == 1 else 'their first points'}"
            lines.append(f"meshes   {len(plan.wall_distance)} checked{left if many else ''}")
        lines += [f"warning  {line}" for line in plan.warnings]
        lines += rebuild_lines
        _emit(payload, lines, as_json=args.json)
        return EXIT_OK

    plan = read_plan(args.plan)
    directory = Path(args.plan).parent
    return _sweep_run(args, plan, directory, store=store)


_RECIPES = {"linear": "even steps", "log": "logarithmic steps", "symmetric": "mirrored steps"}
_SAMPLES = {"latin_hypercube": "Latin hypercube", "sobol": "Sobol"}


def _axes(plan: SweepPlan) -> list[dict[str, Canonicalisable]]:
    # Each axis as the plan's record holds it, with its form and the assignments at its origin; a
    # sample has none, since each of its points starts from scratch.
    found: list[dict[str, Canonicalisable]] = []
    for position, axis in enumerate(plan.document["axes"]):
        form = next((key for key in ("generate", "sample", "csv") if key in axis), "listed")
        origin, at = None, None
        if form != "sample":
            origin = axis["origin"]
            root = next(each for each in plan.points if each.coordinates[position] == origin)
            held = root.assignments
            at = {path: held[path] for path in axis["paths"] if path in held}
        found.append({**axis, "form": form, "origin": origin, "origin_value": at})
    return found


def _axis_line(axis: Mapping[str, Canonicalisable]) -> str:
    if axis["form"] == "generate":
        made = _RECIPES[axis["generate"]["kind"]]
    elif axis["form"] == "sample":
        drawn = axis["sample"]
        made = f"{_SAMPLES[drawn['method']]} sample, seed {drawn['seed']}"
    elif axis["form"] == "csv":
        made = f"rows of {axis['csv']['file']}"
    else:
        made = "listed"
    at: Mapping[str, Canonicalisable] | None = axis["origin_value"]
    if at is None:
        start = "each from scratch"
    elif len(at) == 1:
        start = f"origin {worded(*at.values())}"
    elif len(at) == 2:
        start = f"origin {worded(at)}"
    else:  # as many fields as an ablation sets do not fit a line; --json lists them
        start = (
            f"origin value {axis['origin'] + 1} of {axis['length']}, which sets {len(at)} fields"
        )
    return f"{axis['name']}: {axis['length']} value(s), {made}, {start}"


def _sweep_script(args: argparse.Namespace) -> int:
    from nanopnp.io.store import Store, atomic_write_bytes
    from nanopnp.sweep import cluster
    from nanopnp.sweep.plan import read_plan

    slurm = args.scheduler == "slurm"
    _refuse_other_schedulers(args, args.parser)
    plan = read_plan(args.plan)
    out: Path = args.out or args.plan.parent / ("submit.sh" if slurm else "run.sh")
    # The root as the store resolves it: a script names every path in full.
    store = Store(args.store).root
    if slurm:
        texts = cluster.slurm(
            plan,
            args.plan,
            store=store,
            runs=args.runs,
            workdir=args.workdir,
            out=out,
            time=args.time or cluster.TIME_LIMIT,
            concurrency=args.concurrency or cluster.CONCURRENCY,
            array_size=args.array_size or cluster.ARRAY_SIZE,
            directives=args.directive or (),
        )
    else:
        texts = cluster.shell(
            plan,
            args.plan,
            store=store,
            runs=args.runs,
            workdir=args.workdir,
            out=out,
            workers=args.workers or plan.workers or 1,
        )
    for path, text in texts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        # As bytes: these are bash scripts, which a carriage return written on Windows breaks.
        atomic_write_bytes(path, text.encode("utf-8"))
    first, *_ = texts
    lines = [f"script   {path}" for path in texts]
    lines.append(
        f"Read {'them' if len(texts) > 1 else 'it'} first, then run: bash {shlex.quote(str(first))}"
    )
    _emit({"scripts": [str(path) for path in texts]}, lines, as_json=args.json)
    return EXIT_OK


def _refuse_other_schedulers(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    slurm = {
        "--time": args.time,
        "--concurrency": args.concurrency,
        "--array-size": args.array_size,
        "--directive": args.directive,
    }
    unread = {"--workers": args.workers} if args.scheduler == "slurm" else slurm
    given = [flag for flag, value in unread.items() if value is not None]
    if given:
        parser.error(f"A {args.scheduler} script has no use for {listed(given)}. Leave it out.")


def _sweep_import(args: argparse.Namespace) -> int:
    from nanopnp.core.errors import InvalidValueError
    from nanopnp.io.store import atomic_write_bytes
    from nanopnp.sweep.document import load_sweep

    source: Path = args.document
    document = load_sweep(source).imported()
    written = document.written()
    if args.out is None:
        text = yaml.safe_dump(written, sort_keys=False)
        _emit({"document": written}, [text.rstrip("\n")], as_json=args.json)
        return EXIT_OK
    out: Path = args.out
    if out.resolve() == source.resolve():
        raise InvalidValueError(
            f"--out names the sweep file that is read, {source}. Writing over it loses its "
            "comments and its link to the CSV. Give another file."
        )
    if out.resolve().parent != source.resolve().parent and not document.base.is_absolute():
        # A base case is named beside the sweep file, and the copy lies in another folder.
        written["base"] = _named_from(document.base_path(source), out.resolve().parent)
    out.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_bytes(out, yaml.safe_dump(written, sort_keys=False).encode("utf-8"))
    _emit({"sweep": str(out)}, [f"sweep    {out}"], as_json=args.json)
    return EXIT_OK


def _named_from(path: Path, folder: Path) -> str:
    try:
        return path.relative_to(folder, walk_up=True).as_posix()
    except ValueError:  # another drive
        return path.as_posix()


def _mesh_error(args: argparse.Namespace) -> int:
    from nanopnp.api.case import Case
    from nanopnp.api.session import Session
    from nanopnp.cli.reading import dataset_lines
    from nanopnp.io.store import Store
    from nanopnp.sweep.collect import DATASET_FILENAME

    result = Session(Store(args.store)).mesh_error(Case.load(args.case), workers=args.workers or 1)
    lines = dataset_lines(result.directory / DATASET_FILENAME, result.dataset)
    _emit(dict(result.dataset.summary), lines, as_json=args.json)
    return EXIT_OK


def _refuse_another_plan(directory: Path, digest: str) -> None:
    from nanopnp.sweep.plan import PLAN_FILENAME, SweepPlanError, read_plan

    existing = directory / PLAN_FILENAME
    if existing.is_file() and read_plan(existing).hash != digest:
        raise SweepPlanError(
            f"{directory} already holds the plan of a different sweep. Its member records "
            "are then collected against points they were not solved for. Choose another "
            "--directory, or remove that one."
        )


def _refuse_unread_options(args: argparse.Namespace, parser: argparse.ArgumentParser) -> None:
    unread = [
        flag
        for flag, given in (
            ("--workers", (args.workers or 1) > 1),
            ("--fail-fast", args.fail_fast),
            ("--csv", args.csv),
        )
        if given
    ]
    if args.index is not None and unread:
        parser.error(
            "--index runs one member in this process and writes no dataset. Leave out "
            f"{listed(unread)}. 'sweep collect --csv' writes the dataset and its CSV once the "
            "members are done."
        )


def _sweep_run(args: argparse.Namespace, plan: SweepPlan, directory: Path, *, store: Store) -> int:
    from nanopnp.api.session import Session
    from nanopnp.api.sweep import run_plan, run_point
    from nanopnp.sweep.plan import SweepPlanError

    if args.index is not None:
        member = run_point(plan, args.index, session=Session(store), directory=directory)
        _emit(
            member.row(),
            [f"point {member.index} {member.point_id} {member.status}"],
            as_json=args.json,
        )
        # The member's own exit code, so a job array can branch per member.
        return member.exit_class

    indices: range | None = None
    if args.wave is not None:
        waves = plan.waves()
        # Named rather than IndexError; a negative index would silently select from the end.
        if not 0 <= args.wave < len(waves):
            raise SweepPlanError(
                f"This plan has {len(waves)} waves, 0 to {len(waves) - 1}. "
                f"There is no wave {args.wave}."
            )
        first, last = waves[args.wave]
        indices = range(first, last)
    # --workers overrides the plan's default and reaches no manifest.
    workers = args.workers if args.workers is not None else (plan.workers or 1)
    members = run_plan(
        plan,
        directory,
        session=Session(store),
        workers=workers,
        indices=indices,
        fail_fast=args.fail_fast,
    )
    # Same files and route as a local run: see _sweep_dataset.
    artefact = _sweep_dataset(args, plan, directory)
    counts: dict[str, int] = {}
    for member in members:
        counts[member.status] = counts.get(member.status, 0) + 1
    lines = [f"dataset  {directory / 'dataset.json'}"]
    lines += [f"{status:<16} {count}" for status, count in sorted(counts.items())]
    _emit(dict(artefact.summary), lines, as_json=args.json)
    # Zero when every member reached a terminal state: non-convergence at a hard envelope's
    # corners is a result, not a failure (--fail-fast opts out).
    if args.fail_fast and any(member.status != "ok" for member in members):
        return next(member.exit_class for member in members if member.status != "ok")
    return EXIT_OK


def _sweep_collect(args: argparse.Namespace, plan: SweepPlan, directory: Path) -> int:
    artefact = _sweep_dataset(args, plan, directory)
    counts = artefact.summary.get("counts", {})
    lines = [f"dataset  {directory / 'dataset.json'}"]
    lines += [f"{status:<16} {count}" for status, count in sorted(dict(counts).items())]
    if args.csv:
        lines.append(f"csv      {directory / 'dataset.csv'}")
    _emit(dict(artefact.summary), lines, as_json=args.json)
    return EXIT_OK


def _sweep_dataset(args: argparse.Namespace, plan: SweepPlan, directory: Path) -> SweepArtefact:
    from nanopnp.sweep.collect import collect, write_csv

    artefact = collect(plan, directory)
    if getattr(args, "csv", False):
        write_csv(artefact, directory)
    return artefact


def register(subparsers: Subparsers) -> None:
    """Add the sweep subcommand with its plan, run, collect, script and import actions."""
    # FR-24
    sweep = subparsers.add_parser(
        "sweep", help="Plan, run or collect a parameter sweep, or script it for a cluster."
    )
    actions = sweep.add_subparsers(dest="action", required=True)

    planner = _common(actions.add_parser("plan", help="Enumerate and check every point."))
    planner.add_argument("document", type=Path, help="The sweep file (schema: nanopnp/sweep/v0.5).")
    planner.add_argument("--store", type=Path, default=None, help="The root of the artefact store.")
    planner.add_argument(
        "--no-mesh-check",
        action="store_true",
        # NUM-34
        help="Skip the wall-distance gate on the meshes that the points solve on, and build no "
        "mesh. The plan then checks the combinatorics alone, for a machine with no NGSolve.",
    )
    planner.add_argument(
        "--directory",
        type=Path,
        default=None,
        help="Write the plan and its member records here instead of the store's "
        "sweeps/<name>-<hash>/. A directory that holds a different plan is refused.",
    )
    planner.set_defaults(handler=_sweep)

    runner = _common(
        actions.add_parser(
            "run",
            help="Dispatch a plan's members.",
            description="Run the members of a sweep plan. With --workers above 1, each worker is "
            "pinned to one thread, so --workers sets how many cores are used. In each worker, "
            "sweep/run.py pin_threads sets OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and "
            "MKL_NUM_THREADS to 1.",
        )
    )
    runner.add_argument("plan", type=Path, help="The plan file that 'sweep plan' wrote.")
    runner.add_argument("--store", type=Path, default=None, help="The root of the artefact store.")
    runner.add_argument(
        "--runs",
        type=Path,
        default=None,
        metavar="FOLDER",
        help="The folder that keeps the members' run folders, such as a project's runs/. The "
        "default is runs/ in the store.",
    )
    target = runner.add_mutually_exclusive_group()
    target.add_argument(
        "--index",
        type=int,
        default=None,
        help="Run one member. The command exits with that member's own code.",
    )
    target.add_argument("--wave", type=int, default=None, help="Run one wave of the forest.")
    runner.add_argument(
        "--workers",
        type=_positive_int,
        default=None,
        help="The count of independent worker processes. The default is the sweep document's "
        "workers:, or 1.",
    )
    runner.add_argument(
        "--fail-fast", action="store_true", help="Stop at the first member that does not succeed."
    )
    runner.add_argument("--csv", action="store_true", help="Also write the flat CSV export.")
    runner.set_defaults(handler=_sweep, parser=runner)

    collector = _common(actions.add_parser("collect", help="Build the dataset from the members."))
    collector.add_argument("plan", type=Path, help="The plan file that 'sweep plan' wrote.")
    collector.add_argument("--csv", action="store_true", help="Also write the flat CSV export.")
    collector.set_defaults(handler=_sweep)

    writer = _common(
        actions.add_parser(
            "script",
            help="Write a script that runs a plan on a cluster.",
            description="Write a script that runs a sweep plan wave by wave and then collects its "
            "dataset. With --scheduler slurm, it submits each wave as job arrays, each after the "
            "one before. With --scheduler shell, it runs the waves itself, for a workstation or "
            "as the start of a script for another scheduler. The paths in it are this computer's, "
            "so plan the sweep and write the script where they run.",
        )
    )
    writer.add_argument("plan", type=Path, help="The plan file that 'sweep plan' wrote.")
    writer.add_argument("--scheduler", choices=("slurm", "shell"), required=True)
    writer.add_argument("--store", type=Path, default=None, help="The root of the artefact store.")
    writer.add_argument(
        "--runs",
        type=Path,
        default=None,
        metavar="FOLDER",
        help="The folder that keeps the members' run folders, such as a project's runs/. The "
        "default is runs/ in the store.",
    )
    writer.add_argument(
        "--out",
        type=Path,
        default=None,
        metavar="FILE",
        help="The script to write. The default is submit.sh for Slurm and run.sh for the shell, "
        "beside the plan.",
    )
    writer.add_argument(
        "--workdir",
        type=Path,
        default=Path(),
        help="The folder the script works in. The default is the current one.",
    )
    writer.add_argument(
        "--time", default=None, help="Slurm: each job's time limit. The default is 02:00:00."
    )
    writer.add_argument(
        "--concurrency",
        type=_positive_int,
        default=None,
        help="Slurm: how many points run at once at most. The default is 64.",
    )
    writer.add_argument(
        "--array-size",
        type=_positive_int,
        default=None,
        help="Slurm: how many points one job array holds at most, under the cluster's "
        "MaxArraySize. The default is 1000.",
    )
    writer.add_argument(
        "--directive",
        action="append",
        default=None,
        metavar="NAME=VALUE",
        help="Slurm: a further sbatch option of every job, such as account=my-project. Repeat it "
        "for more.",
    )
    writer.add_argument(
        "--workers",
        type=_positive_int,
        default=None,
        help="Shell: how many points run at once. The default is the sweep document's workers:, "
        "or 1.",
    )
    writer.set_defaults(handler=_sweep_script, parser=writer)

    importer = _common(
        actions.add_parser(
            "import",
            help="Copy the points of a sweep's CSV files into the sweep.",
            description="Write the sweep with the rows of each CSV that it names listed under "
            "assignments:, after which the CSV is not read again. The sweep file that is read "
            "stays as it was. Its comments are not carried over.",
        )
    )
    importer.add_argument(
        "document", type=Path, help="The sweep file (schema: nanopnp/sweep/v0.5)."
    )
    importer.add_argument(
        "--out",
        type=Path,
        default=None,
        metavar="FILE",
        help="The sweep file to write. Without it, the sweep is printed.",
    )
    importer.set_defaults(handler=_sweep_import)

    estimator = _common(
        subparsers.add_parser(
            "mesh-error",
            # FR-46
            help="Estimate each quantity's mesh error on the case's mesh and three finer ones.",
            description="Solve the case on its own mesh and on three finer ones, at "
            "numerics.mesh.size_scale divided by 1.5, 2.25 and 3.375. Report each quantity "
            "with its observed order, its error bar and a verdict. The value reported is the case "
            "mesh's. Another ladder is a sweep file's axis over numerics.mesh.size_scale with "
            "mesh_error in the case's outputs. It costs about eight to twelve runs of the case.",
        )
    )
    estimator.add_argument("case", type=Path, help="The case file.")
    estimator.add_argument(
        "--store", type=Path, default=None, help="The root of the artefact store."
    )
    estimator.add_argument(
        "--workers",
        type=_positive_int,
        default=None,
        help="The count of independent worker processes, each pinned to one thread. The "
        "default is 1.",
    )
    estimator.set_defaults(handler=_mesh_error)
