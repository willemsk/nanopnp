"""Compute, take in, fetch and check the data of the documentation's explainers.

Each study is a file ``docs/explainers/<name>.yaml``. Its data are the index
``docs/explainers/<name>.json`` and the maps in the release ``explainer-data``. The library does
the work, in ``nanopnp.validation.explainers`` and the two modules beside it.

By the job that a person starts (``.github/workflows/trial-fixture.yml``)::

    uv run docs/scripts/explainers.py prepare --files F     # the meshes and atoms, by digest
    uv run docs/scripts/explainers.py plan --jobs           # the jobs' names as JSON
    uv run docs/scripts/explainers.py get RUN --files F     # those files, from the release
    uv run docs/scripts/explainers.py run JOB --files F --out O
    uv run docs/scripts/explainers.py export JOB --files F --out O --run RUN

By hand, and by each phase's close::

    uv run docs/scripts/explainers.py take RUN              # just explainer-data RUN
    uv run docs/scripts/explainers.py pages                 # the pages' tables, as take writes them
    uv run docs/scripts/explainers.py confirm               # just explainer-confirm

By a build of the documentation, after ``generate.py``::

    uv run docs/scripts/explainers.py check                 # exit 1 where a page would mislead
    uv run docs/scripts/explainers.py fetch                 # the maps, into docs/_generated/
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path

from explainer_pages import END, START, drawable, lost_links, page_of, written

from nanopnp.core.errors import NanopnpError
from nanopnp.core.public import __version__
from nanopnp.validation.explainer_index import (
    Confirmed,
    Index,
    Pins,
    checked,
    compared,
    fetched,
    load_index,
    read_part,
    solver_digest,
    write_index,
)
from nanopnp.validation.explainers import Study, compiled, load_study

ROOT = Path(__file__).resolve().parents[2]
STUDIES = ROOT / "docs" / "explainers"
PAGES = ROOT / "docs" / "explore"
MAPS = ROOT / "docs" / "_generated" / "explainers" / "maps"
RELEASE = "explainer-data"
DOWNLOADS = f"https://github.com/willemsk/nanopnp/releases/download/{RELEASE}"
PREPARED = "2wcd-prepared.pdb"

logger = logging.getLogger("explainers")


def studies() -> list[Study]:
    """Return every study, by name, each one that its page can show."""
    return [
        drawable(load_study(path))
        for path in sorted(STUDIES.glob("*.yaml"))
        if not path.name.endswith(".case.yaml")
    ]


def index_of(study: Study) -> Path:
    """Return the file of a study's index."""
    return STUDIES / f"{study.name}.json"


def study_of(job: str) -> Study:
    """Return the study that a job is a part of."""
    for study in studies():
        if job in {each.name for each in compiled(study).jobs()}:
            return study
    raise SystemExit(f"no study has the job {job!r}; `plan` lists them")


def download(name: str) -> bytes:
    """Return a file of the release."""
    with urllib.request.urlopen(f"{DOWNLOADS}/{name}", timeout=120) as answer:
        return bytes(answer.read())


def today() -> str:
    """Return the date, in UTC."""
    return datetime.now(UTC).date().isoformat()


def store_in(folder: Path):  # noqa: ANN201
    """Return a session whose store is in ``folder``."""
    # The solver is imported only by the commands that solve.
    from nanopnp.api.session import Session
    from nanopnp.io.store import Store

    return Session(Store(folder / "store"))


def prepare(files: Path, work: Path) -> int:
    """Make every study's meshes and atoms into ``files``, with their record ``pins.json``."""
    from nanopnp.api.case import Case
    from nanopnp.validation.explainer_export import prepared

    work.mkdir(parents=True, exist_ok=True)
    session = store_in(work)
    pins: dict[str, Pins] = {}
    done: dict[str, Pins] = {}
    for study in studies():
        base = work / study.base_path().name
        shutil.copyfile(study.base_path(), base)
        case = Case.load(base)
        if case.structure is not None and not (work / PREPARED).is_file():
            script = ROOT / "examples" / "06-pdb-to-mesh" / "prepare.py"
            structure = ROOT / "tests" / "data" / "structures" / "2wcd.pdb.gz"
            subprocess.run(
                [sys.executable, str(script), str(structure), PREPARED], cwd=work, check=True
            )
        # Two studies that share a base and a check share the files too.
        key = json.dumps([study.base.name, study.mesh_check.set], sort_keys=True)
        if key not in done:
            done[key] = prepared(study, case, files, session=session).pins
        pins[study.name] = done[key]
        logger.info(
            "%s: %d elements, and %d on the mesh check",
            study.name,
            pins[study.name].mesh.elements,
            pins[study.name].check.elements,
        )
    text = json.dumps({name: each.model_dump() for name, each in pins.items()}, indent=1)
    (files / "pins.json").write_text(text + "\n", encoding="utf-8")
    return 0


def pins_in(folder: Path) -> dict[str, Pins]:
    """Return each study's pinned files as ``prepare`` recorded them."""
    held = json.loads((folder / "pins.json").read_text(encoding="utf-8"))
    return {name: Pins.model_validate(each) for name, each in held.items()}


def get(number: str, files: Path) -> int:
    """Download a run's meshes and atoms into ``files``, each checked against its digest."""
    from nanopnp.validation.explainer_export import Prepared

    files.mkdir(parents=True, exist_ok=True)
    (files / "pins.json").write_bytes(download(f"pins-{number}.json"))
    for pins in pins_in(files).values():
        held = Prepared(pins, files)
        for path in held.files():
            path.write_bytes(download(path.name))
        held.verify()
    return 0


def plan(*, jobs: bool) -> int:
    """Print the jobs of every study, with the states each solves, or their names as JSON."""
    found = [(each, job) for each in map(compiled, studies()) for job in each.jobs()]
    if jobs:
        print(json.dumps([job.name for _, job in found]))
        return 0
    for each, job in found:
        sweeps = each.sweeps(job)
        print(f"{job.name}: {len(each.solved(job))} states in {len(sweeps)} sweeps")
    return 0


def run(job: str, files: Path, out: Path, workers: int | None) -> int:
    """Solve a job's states on the pinned files."""
    from nanopnp.validation.explainer_export import Prepared, solved

    study = study_of(job)
    found = compiled(study)
    (part,) = (each for each in found.jobs() if each.name == job)
    held = Prepared(pins_in(files)[study.name], files)
    held.verify()
    # A solve on the default mesh holds up to 3.3 GB, so a runner takes two at once.
    count = workers or (2 if part.mesh_check else min(4, os.cpu_count() or 1))
    case = held.case(found.base, part)
    outcomes = solved(
        found,
        found.sweeps(part, base=case),
        out / "sweeps",
        base=case,
        session=store_in(out),
        workers=count,
    )
    own = {state.id for state in found.solved(part)}
    ended = [each.member.status for each in outcomes if each.state.id in own]
    print(f"{job}: {ended.count('ok')} of {len(own)} states solved")
    return 0


def export(job: str, files: Path, out: Path, number: str) -> int:
    """Write a job's part of the index and its archive of maps into ``out/release``."""
    from nanopnp.validation.explainer_export import Prepared, computed_now, exported, recorded

    study = study_of(job)
    found = compiled(study)
    (part,) = (each for each in found.jobs() if each.name == job)
    held = Prepared(pins_in(files)[study.name], files)
    case = held.case(found.base, part)
    sweeps = found.sweeps(part, base=case)
    # The run's own day, so that its jobs agree where they end on two.
    day = os.environ.get("EXPLAINERS_DATE") or today()
    path = exported(
        found,
        part,
        recorded(found, sweeps, out / "sweeps", base=case),
        out / "release",
        computed=computed_now(study, ROOT, date=day, run=number),
        store=store_in(out).store,
        pins=held.pins,
    )
    # The parts of every computation stand in one release, so each carries its run.
    path.rename(path.with_name(f"part-{number}-{job}.json"))
    print("\n".join(str(each) for each in sorted((out / "release").iterdir())))
    return 0


def take(number: str) -> int:
    """Join the parts of a run into the indexes, and say what moved since the ones before."""
    from nanopnp.validation.explainer_export import joined

    pins = json.loads(download(f"pins-{number}.json"))
    # Every study is joined before one is written: a second try after a lost download would compare
    # an index that the first had written with itself.
    taken: list[tuple[Study, Index]] = []
    for study in studies():
        found = compiled(study)
        parts = []
        for job in found.jobs():
            name = f"part-{number}-{job.name}.json"
            target = MAPS.parent / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(download(name))
            parts.append(read_part(target))
            target.unlink()
        taken.append((study, joined(found, parts, Pins.model_validate(pins[study.name]))))
    for study, index in taken:
        path = index_of(study)
        before = load_index(path) if path.is_file() else None
        write_index(index, path)
        counts = {
            status: sum(state.status == status for state in index.states)
            for status in ("solved", "refused", "not converged", "not computed")
        }
        print(f"{study.name}: " + ", ".join(f"{held} {name}" for name, held in counts.items()))
        if before is not None:
            moved = compared(before, {state.id: state for state in index.states})
            print("\n".join(f"  {line}" for line in moved) or "  no state moved by more than 1%")
    print("Draw the figures again: uv run docs/scripts/explainers.py fetch, then")
    print("uv run docs/scripts/figures.py")
    return pages()


def indexes() -> Iterable[tuple[Study, Index]]:
    """Yield each study that has an index, with it."""
    for study in studies():
        if index_of(study).is_file():
            yield study, load_index(index_of(study))


def stale() -> Iterable[tuple[Path, str | None]]:
    """Yield each page whose table is not its index's, with its text put right.

    The text is None where the page is missing, or has no place for the table.
    """
    for study, index in indexes():
        path = page_of(PAGES, study.name)
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        right = written(text, index)
        if right != text:
            yield path, right


def _placeless(path: Path) -> str:
    if not path.is_file():
        return f"docs/explore/{path.name} does not exist, and its data are there. Write the page."
    return (
        f"docs/explore/{path.name} has no place for its table. Put the two lines {START} and {END} "
        "into its figure, once each."
    )


def pages() -> int:
    """Write the label and the table of each page that shows an index."""
    missing = 0
    for path, text in stale():
        if text is None:
            print(f"error: {_placeless(path)}", file=sys.stderr)
            missing = 1
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
            print(f"wrote the table of docs/explore/{path.name}")
    return missing


def fetch() -> int:
    """Download and unpack the maps of every index, each checked against its digest."""
    for study, index in indexes():
        if index.computed.by == "trial":
            print(f"{study.name}: a trial's maps are in no release, so its page has none")
            continue
        written = fetched(index, MAPS, download)
        print(f"{study.name}: {len(written)} files of maps, computed with {index.computed.version}")
    return 0


def check() -> int:
    """Refuse an index that a page would misread; say where the data are not confirmed."""
    problems: list[str] = []
    for study in studies():
        wrong, notices = checked(study, index_of(study), ROOT)
        problems += wrong
        for line in notices:
            print(f"notice: {line}")
    # An index that does not read is among the problems already.
    if not problems:
        problems += [
            f"docs/explore/{path.name}: its label and table are not those of its index. Run "
            "uv run docs/scripts/explainers.py pages."
            if right is not None
            else _placeless(path)
            for path, right in stale()
        ]
        problems += [
            f"docs/explore/{path.name}: {link} names no state of {study.name}."
            for study, index in indexes()
            if (path := page_of(PAGES, study.name)).is_file()
            for link in lost_links(path.read_text(encoding="utf-8"), index)
        ]
    for line in problems:
        print(f"error: {line}", file=sys.stderr)
    return 1 if problems else 0


def confirm(work: Path, workers: int, *, record: bool) -> int:
    """Solve a few states of each index again, and say whether a new computation is worth it."""
    from nanopnp.validation.explainer_export import Prepared, confirmation

    files = work / "files"
    files.mkdir(parents=True, exist_ok=True)
    for study, index in indexes():
        held = Prepared(index.pins, files)
        for path in held.files():
            if not path.is_file():
                path.write_bytes(download(path.name))
        # An empty store each time: one of an earlier check would give its states back unsolved.
        with tempfile.TemporaryDirectory(dir=work, ignore_cleanup_errors=True) as fresh:
            found = confirmation(
                index,
                compiled(study),
                held,
                Path(fresh) / "sweeps",
                session=store_in(Path(fresh)),
                workers=workers,
            )
        print(
            f"{study.name}, computed with {index.computed.version}: {found.states} states solved "
            f"again, {found.seconds:.0f} s of solver time"
        )
        if found.changes:
            print("  A refresh is worth it:")
            print("\n".join(f"  - {line}" for line in found.changes))
        else:
            print("  Nothing changed that is worth a refresh.")
        if record:
            now = Confirmed(version=__version__, date=today(), solver=solver_digest(ROOT))
            write_index(index.model_copy(update={"confirmed": now}), index_of(study))
    # The pages' labels name the version that the data were checked against.
    return pages() if record else 0


def main(argv: list[str] | None = None) -> int:
    """Run one command."""
    logging.basicConfig(level=logging.INFO, format="%(name)s: %(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # type: ignore[union-attr]
    commands = parser.add_subparsers(dest="command", required=True)

    each = commands.add_parser("prepare", help="make the meshes and the atoms")
    each.add_argument("--files", type=Path, required=True, help="where the pinned files go")
    each.add_argument("--work", type=Path, default=Path("explainers-work"))
    each = commands.add_parser("plan", help="list the jobs of a computation")
    each.add_argument("--jobs", action="store_true", help="their names alone, as JSON")
    each = commands.add_parser("get", help="download a run's meshes and atoms")
    each.add_argument("number")
    each.add_argument("--files", type=Path, required=True, help="where the pinned files go")
    for name, text in (("run", "solve a job's states"), ("export", "write a job's results")):
        each = commands.add_parser(name, help=text)
        each.add_argument("job")
        each.add_argument("--files", type=Path, required=True, help="the pinned files")
        each.add_argument("--out", type=Path, required=True, help="the job's folder")
        if name == "run":
            each.add_argument("--workers", type=int, help="the solves at once")
        else:
            each.add_argument("--run", dest="number", required=True, help="the workflow's run")
    each = commands.add_parser("take", help="take a run's results into docs/explainers/")
    each.add_argument("number")
    commands.add_parser("pages", help="write the pages' labels and tables")
    commands.add_parser("fetch", help="download the maps")
    commands.add_parser("check", help="check the indexes")
    each = commands.add_parser("confirm", help="solve a few states again and compare them")
    each.add_argument("--work", type=Path, default=Path("explainers-work"))
    each.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1))
    each.add_argument("--record", action="store_true", help="write this version into the indexes")

    given = parser.parse_args(argv)
    try:
        match given.command:
            case "prepare":
                return prepare(given.files.resolve(), given.work.resolve())
            case "plan":
                return plan(jobs=given.jobs)
            case "get":
                return get(given.number, given.files.resolve())
            case "run":
                return run(given.job, given.files.resolve(), given.out.resolve(), given.workers)
            case "export":
                return export(given.job, given.files.resolve(), given.out.resolve(), given.number)
            case "take":
                return take(given.number)
            case "pages":
                return pages()
            case "fetch":
                return fetch()
            case "check":
                return check()
            case _:
                return confirm(given.work.resolve(), given.workers, record=given.record)
    except (NanopnpError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
