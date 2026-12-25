"""Write the reduced table of each figure to ``pages/data/`` and name its sources in the manifest.

Run from the repository's root, with the spikes' branches fetched::

    uv run --frozen python <report-out>/scripts/extract.py            # every table
    uv run --frozen python <report-out>/scripts/extract.py S2b-1      # one, and the manifest

A table holds only what its figure draws. Every statistic is computed here, by the rule that the
figure's entry and the spike's brief give, and none in the browser. The animations' tables are the
showcases' (``scripts/showcase/``), and the manifest takes their sources from the tables themselves.
"""

from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import from_spike1
import from_spike2
import from_spike3
import from_spike4
import from_spike5
import from_storyboard
from registry import TABLES, table
from sources import REPORT, REPORT_OUT, Reader, markdown_table
from tables import dump

DATA = REPORT_OUT / "pages" / "data"
ANIMATIONS = ("A1-1", "A2-1", "A5b-1", "A5c-1")
FROM = (from_spike5, from_spike3, from_spike2, from_spike1, from_spike4, from_storyboard)
"""The modules that register the spikes' tables, in the report's order."""


# -- the front part ----------------------------------------------------------------------------


@table("I0-1")
def waves(reader: Reader) -> dict[str, Any]:
    """Return the report's front table, cell by cell, with each row's band and sections."""
    header, rows = markdown_table(reader.text(REPORT, "report.md"), "Item of the replan")
    bands: dict[str, list[dict[str, Any]]] = {}
    for cells in rows:
        # An item reads "Wave 1, step 3: the coupled flux"; the last row names its band alone.
        band = cells[0].split(",")[0]
        spikes = [part.strip() for part in cells[1].split(",") if not part.strip()[0].isalpha()]
        bands.setdefault(band, []).append(
            {"cells": cells, "sections": [f"spike-{name}" for name in spikes]}
        )
    return {"columns": header, "bands": [{"band": k, "rows": v} for k, v in bands.items()]}


# -- the manifest ------------------------------------------------------------------------------


def write_manifest(found: dict[str, list[dict[str, str]]]) -> None:
    """Write ``manifest.json``: each table's digest and every source it was read from."""
    path = DATA / "manifest.json"
    held = json.loads(path.read_text("utf-8"))["tables"] if path.exists() else {}
    tables = {name: held[name] for name in held if (DATA / f"{name}.json").exists()}
    for name, sources in found.items():
        tables[name] = {"written_by": "scripts/extract.py", "sources": sources}
    for name in ANIMATIONS:
        if (DATA / f"{name}.json").exists():
            sources = json.loads((DATA / f"{name}.json").read_text("utf-8"))["sources"]
            tables[name] = {"written_by": "scripts/showcase/", "sources": sources}
    for name, entry in tables.items():
        content = (DATA / f"{name}.json").read_bytes()
        entry["sha256"] = hashlib.sha256(content).hexdigest()
    path.write_text(dump({"tables": dict(sorted(tables.items()))}), encoding="utf-8")


def extract(name: str) -> list[dict[str, str]]:
    """Write one table and return its sources."""
    reader = Reader()
    content = {"figure": name, **TABLES[name](reader)}
    (DATA / f"{name}.json").write_text(dump(content), encoding="utf-8")
    return reader.sources()


def main(names: list[str]) -> None:
    """Extract the tables named, or every one."""
    DATA.mkdir(parents=True, exist_ok=True)
    chosen = names or list(TABLES)
    # One process a table: each has its own modules of its spike, and none waits for another.
    with ProcessPoolExecutor(4) as pool:
        found = dict(zip(chosen, pool.map(extract, chosen), strict=True))
    for name in chosen:
        sys.stdout.write(f"{name}: {(DATA / f'{name}.json').stat().st_size} bytes\n")
    write_manifest(found)


if __name__ == "__main__":
    main(sys.argv[1:])
