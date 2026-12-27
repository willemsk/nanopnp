"""C3 of WP8.01's protocols (D6): a probe's value in the page against ``field_at``, read apart.

    uv run python .claude/scripts/gui/exact.py points [--count 20]
    uv run python .claude/scripts/gui/exact.py check <run dir> <page.json>
    uv run python .claude/scripts/gui/exact.py analysis <page.json>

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

``analysis`` (WP8.12) reads the page Analysis showed, ``kit.cjs``'s ``c3`` over
``analysis.states.json``: ``root``, the project the server held, which outlives it; ``map``, the
potential's map's probes as ``check`` reads a page's, each text led by its probe's name; ``line``,
the axial line's group, first curve and table rows; and ``tables``, the bottom panel's *Probes*,
*Quantities* and *Cut values*, each its rows' texts and the values of the read it shows. It reads
the project's results file and its shown run's fields apart from the server, then compares: the
map and the line as ``check`` does, along the line group's cut; each probe's row with its probe's
place and ``field_at``'s value of the potential and of each ion there, in their display units,
within 10⁻¹² of each quantity's largest nodal magnitude and as the workbench's text; each cut's
row with the lowest and highest of ``axial_cutline``'s, ``radial_cutline``'s or, for a cut
between two points, ``segment_cutline``'s samples and their places, and a cut along r its average
over the section by ``post.sections.section_values`` (WP8.24) with what that average covers; and
each quantity's row with the shown run's record by ``plot.data.qoi_rows``, each ion's charge raised,
in the results file's order. A place's minus is U+2212 (RUL-8.12-15) and its spaces break no line
(WB-21). It prints one JSON object and exits 0 once compared, met or not.
"""

from __future__ import annotations

import argparse
import json
import math
import re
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
        from nanopnp.gui.workbench.interface import Look
        from nanopnp.gui.workbench.scenes import display_of

        unit, factor = display_of(quantity, Look())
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


def _within(shown: object, want: float, largest: float) -> float | None:
    """Return ``|shown - want| / largest``, 0.0 where both are missing, None where one alone is."""
    if shown is None or math.isnan(want):
        return 0.0 if shown is None and math.isnan(want) else None
    return abs(float(shown) - want) / largest if largest > 0 else abs(float(shown) - want)


def _placed(axis: str, value: float) -> str:
    """Return a place, ``r = 1 nm``, written apart from the server.

    Its number has four figures and the minus U+2212, and no line breaks within it: U+00A0 stands
    beside the equals sign and U+202F before the unit.
    """
    number = f"{value:.4g}".replace("-", "\u2212")
    return f"{axis}\u00a0=\u00a0{number}\u202fnm"


def _raised(name: str) -> str:
    """Return a recorded quantity's name with a bracketed ion's charge raised: ``(Na⁺)``."""
    from nanopnp.core.quantities import ion_label

    return re.sub(r"\(([^()]+)\)", lambda ion: f"({ion_label(ion[1])})", name)


def _table_check(
    rows: list[list[str]],
    wanted: list[list[str]],
    values: Any,  # noqa: ANN401
    numbers: list[list[float]],
    largest: list[list[float]],
) -> dict[str, object]:
    """Compare a table's texts with the wanted texts, and its read's values with the numbers."""
    rows_equal = rows == wanted
    relative: list[float | None] = []
    for got, want, scale in zip(values or [], numbers, largest, strict=False):
        for at, number in enumerate(want):
            if math.isnan(scale[at]):
                continue
            relative.append(_within(got[at], number, scale[at]))
    agree = bool(values) and len(values) == len(numbers) and all(d is not None for d in relative)
    worst = max((d for d in relative if d is not None), default=None)
    return {
        "rows": len(rows),
        "wanted_rows": len(wanted),
        "rows_equal": rows_equal,
        "values_compared": len(relative),
        "max_relative": worst,
        "met": bool(rows_equal and agree and worst is not None and worst <= TOLERANCE),
    }


def analysis(page: dict[str, Any]) -> dict[str, object]:
    """Compare what Analysis showed with the library's reads of the project, as the module says."""
    import numpy as np

    from nanopnp.api.project import Project
    from nanopnp.gui.workbench.interface import Look
    from nanopnp.gui.workbench.scenes import display_of
    from nanopnp.io.runs import held_record
    from nanopnp.plot.data import axial_cutline, qoi_rows, radial_cutline, segment_cutline
    from nanopnp.post.sections import section_values

    project = Project.open(page["root"])
    results = project.results.read()
    run = project.results.runs_of("shown")[0]
    fields = project.results.fields(run)
    look = default_look()
    found: dict[str, object] = {"run": str(Path(run).relative_to(project.root))}

    # The map's probes, each text its probe's name and the value's text.
    probes = list(results.probes)
    shown = page["map"]
    names = [probe.label or probe.id for probe in probes]
    texts = list(shown["texts"])
    # A probe's mark reads its name and place, then the value, each minus U+2212 (RUL-8.12-15):
    # "Probe p1 at r = 1 nm, z = 2 nm: 9.633 mV".
    leads = [
        probe.label or f"Probe {probe.id} at {_placed('r', probe.r_nm)}, {_placed('z', probe.z_nm)}"
        for probe in probes
    ]
    led = len(texts) == len(leads) and all(
        text.startswith(f"{lead}: ") for text, lead in zip(texts, leads, strict=True)
    )
    placed = [{"r": p.r_nm, "z": p.z_nm} for p in probes] == shown["points"]
    group = next(g for g in results.plot_groups if g.id == page["line"]["group"])
    cut = next(c for c in results.cuts if c.id == group.cut)  # type: ignore[union-attr]
    mapped = check(
        Path(run),
        {
            "quantity": QUANTITY,
            "points": shown["points"],
            "values": shown["values"],
            "texts": [text.rpartition(": ")[2] for text in texts],
            "cuts": [{**page["line"], "r_nm": cut.at_nm}] if cut.axis == "r" else [],
        },
    )
    found["map"] = {
        "probes": len(probes),
        "named": led,
        "placed": placed,
        "max_relative": mapped["max_relative"],
        "texts_equal": mapped.get("texts_equal"),
        "outside_domain": sum(1 for v in mapped["exact"] if v is None),  # type: ignore[attr-defined]
        "met": bool(mapped["met"]) and led and placed and len(probes) == len(page["map"]["points"]),
    }
    found["line"] = {
        "cut": {"id": cut.id, "axis": cut.axis, "at_nm": cut.at_nm},
        **(mapped["cuts"][0] if mapped.get("cuts") else {"met": False}),  # type: ignore[index]
    }

    keys = ("potential", *fields.species)
    factors = [display_of(key, Look())[1] for key in keys]
    largest = [
        float(np.max(np.abs(field_values(fields, key)[2]))) * factor
        for key, factor in zip(keys, factors, strict=True)
    ]
    r = np.array([p.r_nm for p in probes], dtype=np.float64)
    z = np.array([p.z_nm for p in probes], dtype=np.float64)
    read = [field_at(fields, key, r, z) * factor for key, factor in zip(keys, factors, strict=True)]
    tables = page["tables"]
    extent = max(1.0, *(abs(v) for v in (*r, *z)))
    numbers = [
        [math.nan, p.r_nm, p.z_nm, *(float(values[k]) for values in read)]
        for k, p in enumerate(probes)
    ]
    wanted = [
        [name, look.text(p.r_nm, ""), look.text(p.z_nm, "")]
        + [look.text(None if math.isnan(v) else v, "") for v in row[3:]]
        for name, p, row in zip(names, probes, numbers, strict=True)
    ]
    scales = [[math.nan, extent, extent, *largest] for _ in probes]
    found["probes"] = _table_check(
        tables["probes"]["rows"], wanted, tables["probes"]["values"], numbers, scales
    )

    record = held_record(Path(run))
    quantities = [
        [_raised(row["quantity"]), row["value"], row["unit"]]
        for key in results.quantities
        if record is not None and key in record.quantities
        for row in qoi_rows({key: record.quantities[key]})
    ]
    found["quantities"] = {
        "rows": len(tables["quantities"]["rows"]),
        "rows_equal": tables["quantities"]["rows"] == quantities,
        "met": bool(quantities) and tables["quantities"]["rows"] == quantities,
    }

    cut_numbers: list[list[float]] = []
    cut_texts: list[list[str]] = []
    cut_scales: list[list[float]] = []
    cut_covers: list[str] = []
    for each in results.cuts:
        for key, factor, scale in zip(keys, factors, largest, strict=True):
            if each.axis == "points" and each.ends_nm is not None:
                along, _, _, values = segment_cutline(fields, key, each.ends_nm)
            elif each.axis == "r":
                along, values = axial_cutline(fields, key, r_nm=each.at_nm)
            else:
                along, values = radial_cutline(fields, key, z_nm=each.at_nm)
            if np.isfinite(values).any():
                low, high = int(np.nanargmin(values)), int(np.nanargmax(values))
                row = [
                    math.nan,
                    float(values[low]) * factor,
                    float(along[low]),
                    float(values[high]) * factor,
                    float(along[high]),
                ]
            else:
                row = [math.nan] * 5
            # A cut along r at a fixed z is a section: its row gives the field's average over it.
            average, covers = math.nan, ""
            if each.axis == "z" and each.at_nm is not None:
                section = section_values(fields, key, np.array([each.at_nm]))
                average = float(section.average[0]) * factor
                if not math.isnan(average):
                    covers = "electrolyte and solids" if section.solids[0] else "electrolyte"
            cut_covers.append(covers)
            row.append(average)
            reach = max(1.0, float(np.max(np.abs(along))))
            cut_numbers.append(row)
            cut_scales.append([math.nan, scale, reach, scale, reach, scale])
            cut_texts.append([look.text(None if math.isnan(v) else v, "") for v in row[1:]])
    shown_cuts = tables["cut-values"]["rows"]
    found["cut_values"] = _table_check(
        [list(row[1:6]) for row in shown_cuts],
        cut_texts,
        tables["cut-values"]["values"],
        cut_numbers,
        cut_scales,
    )
    # The last two columns: what the average is taken over (REV-p961-1), and the unit.
    found["cut_values"]["covers_equal"] = [  # type: ignore[index]
        row[6] for row in shown_cuts
    ] == cut_covers
    found["cut_values"]["units_equal"] = [row[7] for row in shown_cuts] == [  # type: ignore[index]
        display_of(key, Look())[0] for _ in results.cuts for key in keys
    ]
    found["cuts"] = [{"id": c.id, "axis": c.axis, "at_nm": c.at_nm} for c in results.cuts]
    found["tolerance"] = TOLERANCE
    found["met"] = all(
        bool(found[part]["met"])  # type: ignore[index]
        for part in ("map", "line", "probes", "quantities", "cut_values")
    ) and all(
        bool(found["cut_values"][part])  # type: ignore[index]
        for part in ("covers_equal", "units_equal")
    )
    return found


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="exact.py")
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("points")
    make.add_argument("--count", type=int, default=20)
    compare = sub.add_parser("check")
    compare.add_argument("run_dir", type=Path)
    compare.add_argument("page", type=Path)
    served = sub.add_parser("analysis")
    served.add_argument("page", type=Path)
    args = parser.parse_args(argv)
    if args.command == "points":
        print(json.dumps(points(args.count)))
    elif args.command == "analysis":
        print(json.dumps(analysis(json.loads(args.page.read_text()))))
    else:
        print(json.dumps(check(args.run_dir, json.loads(args.page.read_text()))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
