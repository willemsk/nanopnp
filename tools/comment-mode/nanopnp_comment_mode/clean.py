"""Remove Comment Mode's bundles: ``uv run just clean-feedback``, which ``--help`` describes."""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from nanopnp.core.errors import InvalidValueError
from nanopnp_comment_mode import bundle

ACTIVE_S = 10 * 60
"""A session with a file written this recently is being written: it is never removed."""

DAY_S = 24 * 60 * 60

RUN = re.compile(r"^qa-\d{8}-\d{6}$")
"""A run of the QA agent, ``tools/qa-agent/``, whose folder lies beside the sessions it filed."""


@dataclass(frozen=True)
class Verdict:
    """What the clean-up does with one session's folder, and why it keeps one."""

    folder: Path
    remove: bool
    why: str


def _changed(path: Path) -> float:
    # A save's part file is moved over its target between the listing and this read.
    try:
        return path.stat().st_mtime
    except FileNotFoundError:
        return 0.0


def newest(found: Path) -> float:
    """Return the newest modification time of the folder and the files in it, in seconds."""
    return max([_changed(found), *(_changed(path) for path in found.rglob("*"))])


def _resolved(found: Path) -> bool:
    try:
        session = bundle.read_session(found)
    except InvalidValueError:
        return False
    return all(
        each.status in bundle.CLOSED for capture in session.captures for each in capture.annotations
    )


def judge(
    base: Path,
    *,
    older_than_days: float = 0.0,
    resolved_only: bool = False,
    now: float | None = None,
) -> list[Verdict]:
    """Judge each session's and QA run's folder under ``base``; any other folder is left alone."""
    if not base.is_dir():
        return []
    at = time.time() if now is None else now
    verdicts: list[Verdict] = []
    for found in sorted(base.iterdir()):
        named = bundle.SESSION.fullmatch(found.name) or RUN.fullmatch(found.name)
        if not found.is_dir() or named is None:
            continue
        age = at - newest(found)
        if age < ACTIVE_S:
            verdicts.append(Verdict(found, remove=False, why="written in the last 10 minutes"))
        elif age < older_than_days * DAY_S:
            verdicts.append(
                Verdict(found, remove=False, why=f"newer than {older_than_days:g} days")
            )
        elif resolved_only and not _resolved(found):
            verdicts.append(Verdict(found, remove=False, why="a comment is still open"))
        else:
            verdicts.append(Verdict(found, remove=True, why=""))
    return verdicts


def main(argv: list[str] | None = None) -> int:
    """Remove the sessions the options choose, or say which with ``--dry-run``."""
    parser = argparse.ArgumentParser(
        prog="just clean-feedback",
        description=(
            "Remove Comment Mode's bundles and the QA agent's runs from $NANOPNP_FEEDBACK, "
            "else .nanopnp/feedback/. "
            "A session written in the last 10 minutes is always kept."
        ),
    )
    parser.add_argument(
        "--older-than-days",
        type=float,
        default=0.0,
        help="Keep a session whose newest file is newer than this many days.",
    )
    parser.add_argument(
        "--resolved-only",
        action="store_true",
        help="Remove only sessions whose every comment is resolved or dismissed, and no QA run.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Say what would go; remove nothing.")
    options = parser.parse_args(argv)
    base = bundle.root()
    verdicts = judge(
        base, older_than_days=options.older_than_days, resolved_only=options.resolved_only
    )
    if not verdicts:
        print(f"No session in {base}.")
    for verdict in verdicts:
        if not verdict.remove:
            print(f"kept {verdict.folder.name}: {verdict.why}")
        elif options.dry_run:
            print(f"would remove {verdict.folder.name}")
        else:
            shutil.rmtree(verdict.folder)
            print(f"removed {verdict.folder.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
