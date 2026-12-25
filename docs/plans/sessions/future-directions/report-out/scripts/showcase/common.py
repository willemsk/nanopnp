"""What the four showcase wrappers share: the worktree, the threads, the log and the hours.

A wrapper runs in a ``git worktree`` of a spike's branch, imports that spike's scripts, and sends
whatever they write to a folder of its own. It never writes into the worktree.
"""

from __future__ import annotations

import csv
import hashlib
import logging
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

THREADS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
SPIKES = "docs/plans/sessions/future-directions/spikes"
HERE = Path(__file__).resolve().parent
REPORT_OUT = HERE.parents[1]
DATA = REPORT_OUT / "pages" / "data"
LOGS = HERE / "logs"
HOURS = LOGS / "core-hours.csv"

log = logging.getLogger("showcase")


def git(worktree: Path, *words: str) -> str:
    """Return what a git command prints in the worktree."""
    done = subprocess.run(["git", *words], cwd=worktree, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def begin(worktree: Path, commit: str, name: str, *, keep: bool = True) -> None:
    """Check the threads, the worktree's commit and that it is clean, and start the log.

    ``keep`` writes the log to ``logs/``; a step that solves nothing leaves the solve's log there.
    """
    loose = [each for each in THREADS if os.environ.get(each) != "1"]
    if loose:
        raise SystemExit(f"Set {', '.join(loose)} to 1: a showcase solves on one thread.")
    head = git(worktree, "rev-parse", "--short=7", "HEAD")
    if head != commit:
        raise SystemExit(f"The worktree is at {head}, and {name} is specified at {commit}.")
    clean(worktree)
    LOGS.mkdir(exist_ok=True)
    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stderr)]
    if keep:
        handlers.append(logging.FileHandler(LOGS / f"{name}.txt", mode="w", encoding="utf-8"))
    form = "%(asctime)s %(name)s %(message)s"
    logging.basicConfig(level=logging.INFO, format=form, handlers=handlers)
    log.info("%s starts in a worktree at %s", name, head)


def clean(worktree: Path) -> None:
    """Refuse to go on where the worktree differs from its commit."""
    changed = git(worktree, "status", "--porcelain")
    if changed:
        raise SystemExit(f"The worktree is not clean:\n{changed}")


def committed(worktree: Path, commit: str, path: str) -> bytes:
    """Return a reference file from git, never from the worktree's own copy."""
    done = subprocess.run(
        ["git", "show", f"{commit}:{path}"], cwd=worktree, capture_output=True, check=True
    )
    return done.stdout


class Tally:
    """A context that adds its wall time, times the cores in use, to the showcases' hours."""

    def __init__(self, animation: str, task: str, cores: int = 1) -> None:
        self.animation, self.task, self.cores = animation, task, cores

    def __enter__(self) -> Tally:
        self.started = time.perf_counter()
        return self

    def __exit__(self, *_: object) -> None:
        wall = time.perf_counter() - self.started
        fresh = not HOURS.exists()
        with HOURS.open("a", newline="", encoding="utf-8") as sink:
            writer = csv.writer(sink, lineterminator="\n")
            if fresh:
                writer.writerow(["animation", "task", "wall_s", "cores", "core_hours"])
            hours = wall * self.cores / 3600.0
            writer.writerow([self.animation, self.task, f"{wall:.1f}", self.cores, f"{hours:.4f}"])
        log.info(
            "%s %s: %.1f s of wall time on %d core", self.animation, self.task, wall, self.cores
        )


def source(branch: str, commit: str, path: str, content: bytes) -> dict[str, str]:
    """Return a manifest's entry for one source."""
    return {
        "branch": branch,
        "commit": commit,
        "path": path,
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def write_table(name: str, content: dict[str, Any]) -> None:
    """Write a table under ``pages/data/`` in the form the extraction uses."""
    sys.path.insert(0, str(REPORT_OUT / "scripts"))
    from tables import dump

    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / f"{name}.json").write_text(dump(content), encoding="utf-8")
