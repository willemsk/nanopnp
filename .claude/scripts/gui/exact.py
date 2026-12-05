"""C3 of WP8.01's protocols (D6): a probe's value in the page against ``field_at``, read apart.

    uv run python .claude/scripts/gui/exact.py points [--count 20]
    uv run python .claude/scripts/gui/exact.py check <run dir> <page.json>

``points`` prints the probe points as JSON, ``[{"r": ..., "z": ...}]`` in nm: ``count`` values of
r uniform on [0, 10), then ``count`` of z uniform on [-10, 15), from
``numpy.random.default_rng(801)``.
``kit.cjs --points`` places a probe at each by command and writes what the page shows.

``check`` reads the run's solved fields (``RunData.open(<run dir>).fields()``), the page's
``{"points": [...], "values": [...]}`` (``kit.cjs``'s ``c3``), and reads ``potential`` at the same
points by ``post.fields.field_at``. It prints one JSON object: each difference relative to the
largest nodal magnitude of ``potential``, the largest of them, and ``met`` where each is at most
10⁻¹², a point outside the domain is null on both sides, and at least one value is compared. A page
that shows fewer values than it was given points is not met, with both counts. It exits 0 once
compared, met or not.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from nanopnp.api.results import RunData
from nanopnp.post.fields import field_at, field_values

SEED = 801
R_NM = (0.0, 10.0)
Z_NM = (-10.0, 15.0)
QUANTITY = "potential"
TOLERANCE = 1e-12


def points(count: int) -> list[dict[str, float]]:
    """Return the probe points: r first, then z, from one generator."""
    import numpy as np

    rng = np.random.default_rng(SEED)
    r = rng.uniform(*R_NM, count)
    z = rng.uniform(*Z_NM, count)
    return [{"r": float(a), "z": float(b)} for a, b in zip(r, z, strict=True)]


def check(run_dir: Path, page: dict[str, Any]) -> dict[str, object]:
    """Compare the page's values with ``field_at``'s, relative to the largest nodal magnitude."""
    import numpy as np

    fields = RunData.open(run_dir).fields()
    if fields is None:
        raise SystemExit(f"exact: {run_dir} holds no fields.npz")
    shown = page["values"]
    if len(shown) != len(page["points"]):
        return {
            "quantity": QUANTITY,
            "count": len(shown),
            "points": len(page["points"]),
            "tolerance": TOLERANCE,
            "met": False,
        }
    r = np.array([p["r"] for p in page["points"]], dtype=np.float64)
    z = np.array([p["z"] for p in page["points"]], dtype=np.float64)
    exact = field_at(fields, QUANTITY, r, z)
    largest = float(np.max(np.abs(field_values(fields, QUANTITY)[2])))
    relative: list[float | None] = []
    agree = True
    for value, want in zip(shown, exact, strict=True):
        if math.isnan(want) or value is None:
            relative.append(None)
            agree = agree and math.isnan(want) and value is None
        else:
            relative.append(abs(float(value) - float(want)) / largest)
    worst = max((d for d in relative if d is not None), default=None)
    return {
        "quantity": QUANTITY,
        "count": len(shown),
        "largest_nodal": largest,
        "exact": [None if math.isnan(v) else float(v) for v in exact],
        "relative": relative,
        "max_relative": worst,
        "tolerance": TOLERANCE,
        "met": agree and worst is not None and worst <= TOLERANCE,
    }


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="exact.py")
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("points")
    make.add_argument("--count", type=int, default=20)
    compare = sub.add_parser("check")
    compare.add_argument("run_dir", type=Path)
    compare.add_argument("page", type=Path)
    args = parser.parse_args(argv)
    if args.command == "points":
        print(json.dumps(points(args.count)))
    else:
        print(json.dumps(check(args.run_dir, json.loads(args.page.read_text()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
