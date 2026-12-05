"""The thread count a run was pinned to, or every core where none was."""

from __future__ import annotations

import os
import sys

PINNING_VARIABLES: tuple[str, ...] = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
"""The variables the command line, a sweep's worker and the workbench pin a run's threads with."""


def pinned_threads() -> int | None:
    """Return the smallest count any of the pinning variables sets, or None where none sets one."""
    counts = [
        int(found) for name in PINNING_VARIABLES if (found := os.environ.get(name, "")).isdigit()
    ]
    return min((count for count in counts if count > 0), default=None)


def _cores() -> int:
    # The cores this process may run on, which an affinity mask (taskset, a scheduler) narrows.
    if sys.version_info >= (3, 13):
        return os.process_cpu_count() or 1
    if hasattr(os, "sched_getaffinity"):
        return len(os.sched_getaffinity(0)) or 1
    return os.cpu_count() or 1


def thread_count() -> int:
    """Return the pinned count, or the cores this process may run on where nothing pinned it."""
    return pinned_threads() or _cores()
