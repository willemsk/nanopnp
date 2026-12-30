"""Fold recorded VER-62 walks into the number-stability golden (WP35 D14)."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any

from nanopnp_dev.stability import (
    FoldError,
    StabilityGolden,
    WalkGolden,
    fold,
    pin_drift,
    relative_drift,
)

GOLDEN = Path(__file__).resolve().parent / "number_stability.json"

HISTORY = Path(__file__).resolve().parents[3] / "specification" / "history"

logger = logging.getLogger("merge_number_stability")


def _recorded(ruling: str) -> bool:
    row = f"| {ruling} |"
    return any(row in path.read_text(encoding="utf-8") for path in sorted(HISTORY.glob("*.md")))


def _log_moves(before: WalkGolden, record: dict[str, Any], ruling: str) -> None:
    pinned = before.meshes[before.reference_mesh].floats()
    for name, text in sorted(record["values"].items()):
        old, new = pinned[name], float.fromhex(text)
        logger.info(
            "%s, %s: %.10e -> %.10e, moved %.3e (%s)",
            record["walk"],
            name,
            old,
            new,
            relative_drift(new, old),
            ruling,
        )


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", nargs="?", type=Path, help="the recording directory")
    parser.add_argument(
        "--entry", type=Path, action="append", default=[], help="a record a CI leg printed"
    )
    parser.add_argument("--replace", action="store_true", help="re-pin a known mesh's values")
    parser.add_argument(
        "--update",
        action="store_true",
        help="re-pin each walk on a dependency update, within the ceiling",
    )
    parser.add_argument(
        "--bound",
        type=float,
        help="with --update, the largest drift from each pin; each walk keeps its new mesh alone",
    )
    parser.add_argument(
        "--ruled",
        metavar="RULING",
        help="re-pin each walk at any drift, on the author's ruling of this name; each walk keeps "
        "its new mesh alone",
    )
    arguments = parser.parse_args(argv)
    if arguments.ruled is not None:
        if arguments.update or arguments.replace:
            parser.error("--ruled is taken without --update and --replace")
        if not _recorded(arguments.ruled):
            parser.error(f"no record of specification/history/ holds the ruling {arguments.ruled}")
    if arguments.bound is not None and not arguments.update:
        parser.error("--bound is taken by --update alone")
    golden = StabilityGolden.read(GOLDEN) if GOLDEN.exists() else StabilityGolden.empty()
    paths = list(arguments.entry)
    if arguments.directory is not None:
        paths += sorted(arguments.directory.glob("*.json"))
    for path in paths:
        record = json.loads(path.read_text(encoding="utf-8"))
        before = golden.walks.get(record["walk"])
        try:
            if arguments.update:
                drift, quantity = pin_drift(golden, record)
                logger.info(
                    "%s: %s -> %s, largest drift %.3e (%s)",
                    record["walk"],
                    before.reference_mesh[:12] if before else "none",
                    record["mesh_hash"][:12],
                    drift,
                    quantity,
                )
            golden = fold(
                golden,
                record,
                replace=arguments.replace,
                update=arguments.update,
                bound=arguments.bound,
                ruled=arguments.ruled,
            )
        except FoldError as error:
            raise SystemExit(f"{path}: {error}") from error
        if arguments.ruled is not None and before is not None:
            _log_moves(before, record, arguments.ruled)
        walk = golden.walks[record["walk"]]
        for mesh in sorted(set(before.meshes if before else {}) - set(walk.meshes)):
            logger.info("%s: mesh %s removed", record["walk"], mesh[:12])
        logger.info(
            "%s on %s: mesh %s, %d meshes, mesh-moved tolerance %s",
            record["walk"],
            record["environment"],
            record["mesh_hash"][:12],
            len(walk.meshes),
            "none" if walk.moved_tolerance is None else f"{walk.moved_tolerance:.3e}",
        )
    golden.write(GOLDEN)
    return 0


if __name__ == "__main__":
    sys.exit(main())
