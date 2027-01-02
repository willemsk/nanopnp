"""The comparison's command: solve a shard, make the marks, judge a set, or write its record."""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from pydantic import ValidationError

from nanopnp.core.errors import NanopnpError
from nanopnp.io.store import atomic_write_bytes
from nanopnp_dev.comparison import judge, marks, record
from nanopnp_dev.comparison.cases import CLYA_AS
from nanopnp_dev.comparison.sets import SETS, SHARDS
from nanopnp_dev.comparison.shapes import read_shards
from nanopnp_dev.comparison.solve import solve
from nanopnp_dev.comparison.tables import read_tables

__all__ = ["COMPARISON_FILE", "main"]

logger = logging.getLogger("nanopnp_dev.comparison")

COMPARISON_FILE = "comparison.json"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m nanopnp_dev.comparison")
    legs = parser.add_subparsers(dest="leg", required=True)
    leg = legs.add_parser("solve", help="solve a shard and write its file")
    leg.add_argument("shard", choices=sorted(SHARDS))
    leg.add_argument("--out", type=Path, required=True)
    leg.add_argument("--size-scale", type=float, default=1.0)
    leg = legs.add_parser("marks", help="make the marks from the files of their shards")
    leg.add_argument("--from", dest="folder", type=Path, required=True)
    leg.add_argument("--out", type=Path, default=marks.marks_file(CLYA_AS))
    leg = legs.add_parser("judge", help="judge a set from the files of its shards")
    leg.add_argument("set", choices=sorted(set(SETS) - {"marks"}))
    leg.add_argument("--from", dest="folder", type=Path, required=True)
    leg.add_argument("--marks", type=Path, default=marks.marks_file(CLYA_AS))
    leg = legs.add_parser("record", help="write the files of the full set that are committed")
    leg.add_argument("--from", dest="folder", type=Path, required=True)
    return parser


def _judge(args: argparse.Namespace) -> int:
    registered, tables = marks.read_marks(args.marks), read_tables(CLYA_AS.folder)
    shards = read_shards(args.folder, SETS[args.set])
    compared = judge.from_shards(args.set, shards, registered, tables)
    atomic_write_bytes(
        args.folder / COMPARISON_FILE,
        (compared.model_dump_json(by_alias=True, exclude_none=True, indent=1) + "\n").encode(),
    )
    sys.stdout.write(record.markdown(compared, registered, tables) + "\n")
    return 1 if compared.failures() else 0


def _record(folder: Path) -> None:
    path = marks.marks_file(CLYA_AS)
    registered, tables = marks.read_marks(path), read_tables(CLYA_AS.folder)
    made, compared, found = record.make_record(
        read_shards(folder, SETS["full"]), registered, tables, CLYA_AS, marks_path=path
    )
    committed = record.record_file(CLYA_AS)
    if committed.is_file():
        try:
            moved = record.moved(made, record.read_record(committed))
        except ValidationError as error:
            # A record of an earlier schema, which this run replaces.
            logger.warning("The last record does not read, so nothing is compared: %s", error)
        else:
            sys.stdout.writelines(f"moved: {words}\n" for words in moved)
            sys.stdout.write(f"results moved since the last record: {len(moved)}\n")
    for written in record.write_files(made, compared, found, registered, CLYA_AS):
        logger.info("wrote %s", written)


def main(argv: Sequence[str] | None = None) -> int:
    """Run a leg of the comparison, and return its exit code."""
    args = _parser().parse_args(argv)
    try:
        if args.leg == "solve":
            logger.info("wrote %s", solve(args.shard, args.out, size_scale=args.size_scale))
        elif args.leg == "marks":
            shards = read_shards(args.folder, SETS["marks"])
            made = marks.from_shards(shards, CLYA_AS)
            logger.info("wrote %s", marks.write_marks(made, args.out))
            sys.stdout.write(record.marks_markdown(made))
        elif args.leg == "judge":
            return _judge(args)
        else:
            _record(args.folder)
    except NanopnpError as error:
        logger.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":  # pragma: no cover - the module is run as a script
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    sys.exit(main())
