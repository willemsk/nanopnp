"""The reference of Spike 3: 360 blocked-pore solves, and the open pore at each bias."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from blocked_pore import (
    BIASES_V,
    POSITIONS_NM,
    RATIOS,
    RESULTS,
    Task,
    conditions_at,
    run_all,
    script_arguments,
    start_logging,
    write_table,
)

logger = logging.getLogger(__name__)

_KEY = ("ratio", "z_nm", "bias_mV", "charge_e")


def _tasks() -> list[Task]:
    opened = [Task(0.0, 0.0, bias, 0.0, note="open") for bias in BIASES_V]
    # The largest spheres first: theirs are the longest solves.
    blocked = [
        Task(ratio, z, each.bias_V, each.charge_e, note="blocked")
        for ratio in reversed(RATIOS)
        for z in POSITIONS_NM
        for each in conditions_at(ratio)
    ]
    return opened + blocked


def _done(log: Path) -> dict[tuple[float, ...], dict[str, Any]]:
    """Return the records a run that stopped part-way has already written."""
    if not log.exists():
        return {}
    records = [json.loads(line) for line in log.read_text().splitlines()]
    return {tuple(each[name] for name in _KEY): each for each in records}


def main() -> None:
    """Solve what the log does not hold, then write the table with each blockade."""
    start_logging()
    options = script_arguments(__doc__ or "")
    found = _done(options.log)
    tasks = _tasks()
    left = [t for t in tasks if (t.ratio, t.z_nm, t.bias_V * 1e3, t.charge_e) not in found]
    logger.info("%d of %d solves are left", len(left), len(tasks))
    run_all(left, log=options.log, workers=options.workers)
    found = _done(options.log)
    opened = {bias: found[0.0, 0.0, bias * 1e3, 0.0]["current_pA"] for bias in BIASES_V}
    rows = []
    for task in tasks:
        row = found[task.ratio, task.z_nm, task.bias_V * 1e3, task.charge_e]
        if task.ratio and "current_pA" in row:
            row["blockade"] = 1.0 - row["current_pA"] / opened[task.bias_V]
        rows.append(row)
    write_table(RESULTS / "reference.csv", rows)
    aborted = [row for row in rows if row["status"] != "ok"]
    logger.info(
        "%d solves, %d aborted, %.2f core-hours",
        len(rows),
        len(aborted),
        sum(row["cpu_s"] for row in rows) / 3600.0,
    )


if __name__ == "__main__":
    main()
