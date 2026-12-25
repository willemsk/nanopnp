"""What the solves for the paper share: the threads, the hours, and how a mesh and a field are kept.

A solve runs in a ``git worktree`` of a spike's commit with that spike's own scripts, and writes to
``~/.cache/nanopnp-paper-figures``. Nothing is written into the worktree.
"""

from __future__ import annotations

import csv
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

CACHE = Path.home() / ".cache" / "nanopnp-paper-figures"
SPIKES = "docs/plans/sessions/future-directions/spikes"
HOURS = Path(__file__).resolve().parent / "core-hours.csv"


def begin(commit: str) -> Path:
    """Check the threads and the worktree's commit, and return the worktree."""
    for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        if os.environ.get(name) != "1":
            raise SystemExit(f"Set {name} to 1.")
    worktree = Path.cwd()
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=worktree, capture_output=True, text=True, check=True
    ).stdout.strip()
    if not head.startswith(commit):
        raise SystemExit(f"The worktree is at {head[:7]}, and this solve belongs to {commit}.")
    sys.dont_write_bytecode = True
    CACHE.mkdir(parents=True, exist_ok=True)
    return worktree


class Tally:
    """A context that adds its processor time to ``core-hours.csv``."""

    def __init__(self, task: str) -> None:
        self.task = task

    def __enter__(self) -> Tally:
        self.started = time.process_time()
        return self

    def __exit__(self, *_: object) -> None:
        hours = (time.process_time() - self.started) / 3600.0
        fresh = not HOURS.exists()
        with HOURS.open("a", newline="", encoding="utf-8") as sink:
            writer = csv.writer(sink, lineterminator="\n")
            if fresh:
                writer.writerow(["task", "core_hours"])
            writer.writerow([self.task, f"{hours:.4f}"])
        sys.stderr.write(f"{self.task}: {hours:.4f} core-hours\n")


def mesh_arrays(mesh: Any) -> dict[str, np.ndarray]:  # noqa: ANN401
    """Return a mesh's points in nm, its triangles with their materials, and its named edges."""
    import ngsolve as ngs

    points = np.array([v.point for v in mesh.vertices])
    cells = [([v.nr for v in e.vertices], e.mat) for e in mesh.Elements(ngs.VOL)]
    edges = [([v.nr for v in e.vertices], e.mat) for e in mesh.Elements(ngs.BND)]
    return {
        "points": points,
        "triangles": np.array([c for c, _ in cells]),
        "materials": np.array([m for _, m in cells]),
        "edges": np.array([e for e, _ in edges]),
        "names": np.array([m for _, m in edges]),
    }


def grid(r: tuple[float, float, int], z: tuple[float, float, int]) -> tuple[np.ndarray, np.ndarray]:
    """Return the axes of a grid of cell centres, so that no sample lies on an interface."""
    axes = []
    for low, high, count in (r, z):
        step = (high - low) / count
        axes.append(low + (np.arange(count) + 0.5) * step)
    return axes[0], axes[1]


def on_grid(mesh: Any, expression: Any, r: np.ndarray, z: np.ndarray) -> np.ndarray:  # noqa: ANN401
    """Return an expression at the grid's points, with the rows along z."""
    radial, axial = np.meshgrid(r, z)
    values = np.asarray(expression(mesh(radial.ravel(), axial.ravel())))
    return values.reshape(len(z), len(r), -1).squeeze()
