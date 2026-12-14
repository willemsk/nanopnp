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

A page of the shared views (WP8.05) names its ``quantity`` and shows values in its display unit
(``gui.workbench.scenes.display_of``), and may hold ``cuts``: each ``{"r_nm", "x", "y", "rows"}``,
the plot's first curve along ``r = r_nm`` and its table's rows of text. A cut is compared with
``plot.data.axial_cutline`` the same way, its z exactly and its values within 10⁻¹², a gap on both
sides; each row's texts must equal the workbench's text of the library's z and value
(``interface.Look``'s, at the settings' defaults, which the measured server keeps). The probes'
texts are compared so too.

A page may hold ``hovers`` (WP8.21's D1): for each point, the value the map read under the pointer,
``{"r_nm", "z_nm", "value", "text", "readout"}`` at the point the map sent, or null where the page
never showed one. Each value is compared with ``field_at`` at the point sent within 10⁻¹² of the
largest nodal magnitude, null where the point is outside the domain; its text must equal the
workbench's text of the library's value, and the readout must end with that text. A null hover is
not met.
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


def default_look() -> Any:  # noqa: ANN401
    """Return the look of the settings' defaults: the measured server's."""
    from nanopnp.gui.web.settings import SETTINGS
    from nanopnp.gui.workbench.interface import Look

    return Look(
        figures=int(str(SETTINGS["significant_figures"].default)),
        style="powers" if SETTINGS["number_style"].default == "powers" else "prefixes",
    )


def cut_check(
    fields: Any,  # noqa: ANN401
    quantity: str,
    factor: float,
    largest: float,
    cut: dict[str, Any],
) -> dict[str, object]:
    """Compare one cut's curve and table with ``axial_cutline``'s, as ``check`` says."""
    import numpy as np

    from nanopnp.plot.data import axial_cutline

    z_nm, values = axial_cutline(fields, quantity, r_nm=float(cut["r_nm"]))
    want = np.where(np.isfinite(values), values * factor, np.nan)
    x = np.array(cut["x"], dtype=np.float64)
    y = np.array([math.nan if v is None else v for v in cut["y"]], dtype=np.float64)
    same_shape = x.shape == z_nm.shape and y.shape == want.shape
    gaps = same_shape and bool(np.array_equal(np.isnan(y), np.isnan(want)))
    z_worst = float(np.max(np.abs(x - z_nm))) if same_shape else None
    y_worst = float(np.nanmax(np.abs(y - want)) / largest) if gaps else None
    look = default_look()
    texts = [
        [look.text(float(a), ""), look.text(float(b), "")] for a, b in zip(z_nm, want, strict=True)
    ]
    rows = cut.get("rows") or []
    rows_equal = len(rows) == len(texts) and all(
        list(row) == text for row, text in zip(rows, texts, strict=True)
    )
    return {
        "r_nm": cut["r_nm"],
        "points": int(x.size),
        "z_max_abs_nm": z_worst,
        "max_relative": y_worst,
        "rows": len(rows),
        "rows_equal": rows_equal,
        "met": bool(
            gaps
            and z_worst is not None
            and z_worst <= TOLERANCE * float(np.max(np.abs(z_nm)))
            and y_worst is not None
            and y_worst <= TOLERANCE
            and rows_equal
        ),
    }


def hover_check(
    fields: Any,  # noqa: ANN401
    quantity: str,
    unit: str,
    factor: float,
    largest: float,
    hovers: list[dict[str, Any] | None],
) -> dict[str, object]:
    """Compare the values read under the pointer with ``field_at``'s, as the module says."""
    import numpy as np

    shown = [h for h in hovers if h is not None]
    look = default_look()
    relative: list[float | None] = []
    agree = len(shown) == len(hovers) and bool(shown)
    texts_equal = True
    readouts_end = True
    for hover in shown:
        r, z = np.array([float(hover["r_nm"])]), np.array([float(hover["z_nm"])])
        want = float(field_at(fields, quantity, r, z)[0]) * factor
        value = hover["value"]
        if math.isnan(want) or value is None:
            relative.append(None)
            agree = agree and math.isnan(want) and value is None
            continue
        relative.append(abs(float(value) - want) / largest)
        texts_equal = texts_equal and hover["text"] == look.text(want, unit)
        readouts_end = readouts_end and str(hover["readout"]).endswith(f", {hover['text']}")
    worst = max((d for d in relative if d is not None), default=None)
    return {
        "count": len(hovers),
        "shown": len(shown),
        "moved_into_plot": sum(1 for h in shown if h.get("moved")),
        "outside_domain": sum(1 for d in relative if d is None),
        "relative": relative,
        "max_relative": worst,
        "texts_equal": texts_equal,
        "readouts_end": readouts_end,
        "met": bool(
            agree and worst is not None and worst <= TOLERANCE and texts_equal and readouts_end
        ),
    }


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
    quantity = page.get("quantity", QUANTITY)
    unit, factor = "", 1.0
    if "quantity" in page:
        from nanopnp.gui.workbench.scenes import display_of

        unit, factor = display_of(quantity)
    r = np.array([p["r"] for p in page["points"]], dtype=np.float64)
    z = np.array([p["z"] for p in page["points"]], dtype=np.float64)
    exact = field_at(fields, quantity, r, z) * factor
    largest = float(np.max(np.abs(field_values(fields, quantity)[2]))) * factor
    relative: list[float | None] = []
    agree = True
    for value, want in zip(shown, exact, strict=True):
        if math.isnan(want) or value is None:
            relative.append(None)
            agree = agree and math.isnan(want) and value is None
        else:
            relative.append(abs(float(value) - float(want)) / largest)
    worst = max((d for d in relative if d is not None), default=None)
    found: dict[str, object] = {
        "quantity": quantity,
        "count": len(shown),
        "largest_nodal": largest,
        "exact": [None if math.isnan(v) else float(v) for v in exact],
        "relative": relative,
        "max_relative": worst,
        "tolerance": TOLERANCE,
        "met": agree and worst is not None and worst <= TOLERANCE,
    }
    if "texts" in page:
        look = default_look()
        wanted = [look.text(float(v), unit) if not math.isnan(v) else None for v in exact]
        texts_equal = all(
            want is None or text == want for text, want in zip(page["texts"], wanted, strict=True)
        )
        found["texts_equal"] = texts_equal
        found["met"] = bool(found["met"]) and texts_equal
    if "hovers" in page:
        hovers = hover_check(fields, quantity, unit, factor, largest, page["hovers"])
        found["hovers"] = hovers
        found["met"] = bool(found["met"]) and bool(hovers["met"])
    if "cuts" in page:
        cuts = [cut_check(fields, quantity, factor, largest, cut) for cut in page["cuts"]]
        found["cuts"] = cuts
        found["met"] = bool(found["met"]) and bool(cuts) and all(c["met"] for c in cuts)
    return found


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
