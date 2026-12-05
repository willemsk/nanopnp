"""The thread count a run was pinned to, or every core where none was."""

from __future__ import annotations

import os

PINNING_VARIABLE = "OPENBLAS_NUM_THREADS"
"""The variable the command line, a sweep's worker and the workbench pin a run's threads with."""


def pinned_threads() -> int | None:
    """Return the count the run's threads were pinned to, or None where nothing pinned them."""
    found = os.environ.get(PINNING_VARIABLE, "")
    return int(found) if found.isdigit() else None


def thread_count() -> int:
    """Return the pinned count, or the machine's cores where nothing pinned it."""
    return pinned_threads() or os.cpu_count() or 1
