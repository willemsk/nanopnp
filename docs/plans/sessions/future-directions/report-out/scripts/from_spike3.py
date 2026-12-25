"""The tables of Spike 3: the landscapes' errors, the blockades and the landscapes themselves."""

from __future__ import annotations

from collections.abc import Sequence
from itertools import pairwise
from typing import Any

from registry import exact, table
from sources import SPIKES, Reader, stated

from nanopnp.core.constants import BOLTZMANN, REFERENCE_TEMPERATURE_K

KT_PN_NM = BOLTZMANN * REFERENCE_TEMPERATURE_K * 1e21
"""``marks.py``'s own: the corrections file's 298.15 K, and 1 pN nm is 1e-21 J."""

RATIOS = (0.1, 0.2, 0.3, 0.5, 0.7)
CONDITIONS = ((50, 0), (25, -4), (50, -4), (100, -4), (50, -8))
"""Bias in mV and charge in e, in the order of the report's table."""


@table("S3-1")
def landscape_errors(reader: Reader) -> dict[str, Any]:
    """Return L1 of each route, ratio and condition."""
    brief = reader.text(SPIKES["3"], "brief.md")
    band = stated(
        brief, r"\*undecided\* where a measure of L1 lies within ([\d.]+) `kT` of its mark"
    )
    return {
        "band_kT": float(band[1]),
        "rows": [
            {
                "route": row["route"],
                "ratio": float(row["ratio"]),
                "bias_mV": int(row["bias_mV"]),
                "charge_e": int(row["charge_e"]),
                "difference_kT": exact(float(row["difference_kT"])),
                "mark_kT": exact(float(row["mark_kT"])),
                "state": row["L1"],
            }
            for row in reader.csv(SPIKES["3"], "results/marks-landscape.csv")
        ],
    }


Key = tuple[float, int, int]


def curves(reader: Reader, path: str) -> dict[Key, list[dict[str, str]]]:
    """Return a file's rows by ratio, bias and charge, each in the order of the positions."""
    found: dict[Key, list[dict[str, str]]] = {}
    for row in reader.csv(SPIKES["3"], path):
        if row.get("note", "blocked") != "blocked" or row.get("status", "ok") != "ok":
            continue
        key = (float(row["ratio"]), int(row["bias_mV"]), int(row["charge_e"]))
        found.setdefault(key, []).append(row)
    for rows in found.values():
        rows.sort(key=lambda row: float(row["z_nm"]))
        if len(rows) != 15:
            raise ValueError(f"A curve has {len(rows)} positions, and the brief has fifteen.")
    return found


LUMEN_NM = (-6.5, 6.5)
"""The ends of the 13 nm lumen."""


@table("S3-2")
def blockades(reader: Reader) -> dict[str, Any]:
    """Return the blockade along the axis at two ratios, for both spheres at +50 mV.

    ``judged`` marks the positions that L3 reads: those at which the whole sphere is in the lumen.
    """
    solved = curves(reader, "results/reference.csv")
    routes = curves(reader, "results/routes.csv")
    panels = []
    for ratio in (0.1, 0.3):
        for charge in (0, -4):
            here, there = solved[ratio, 50, charge], routes[ratio, 50, charge]
            panels.append(
                {
                    "ratio": ratio,
                    "charge_e": charge,
                    "z_nm": [float(row["z_nm"]) for row in here],
                    "judged": [
                        abs(float(row["z_nm"])) + float(row["radius_nm"]) <= LUMEN_NM[1]
                        for row in here
                    ],
                    "reference": [exact(100.0 * float(row["blockade"])) for row in here],
                    "C1": [exact(100.0 * float(row["C1"])) for row in there],
                    "C2": [exact(100.0 * float(row["C2"])) for row in there],
                }
            )
    return {"lumen_nm": list(LUMEN_NM), "panels": panels}


def landscape(z_nm: Sequence[float], force_pN: Sequence[float]) -> list[float]:
    """Return minus the force's integral from the first position, by the trapezoidal rule, in kT."""
    total, curve = 0.0, [0.0]
    for (z0, f0), (z1, f1) in pairwise(zip(z_nm, force_pN, strict=True)):
        total -= 0.5 * (f0 + f1) * (z1 - z0) / KT_PN_NM
        curve.append(total)
    return curve


@table("I3-1")
def landscapes(reader: Reader) -> dict[str, Any]:
    """Return the force and the landscape of each part, by the reference and by both routes.

    The parts are the spike's own (``compare.py``, ``_part_rows``): the flow's part is the force on
    the uncharged sphere, and the charge's part is what the charge adds to it. The uncharged sphere
    was solved at +50 mV alone, so the parts exist at that bias alone.
    """
    solved = curves(reader, "results/reference.csv")
    routes = curves(reader, "results/routes.csv")
    sets = []
    for ratio in RATIOS:
        for bias, charge in CONDITIONS:
            if (ratio, bias, charge) not in solved:
                continue
            here, there = solved[ratio, bias, charge], routes[ratio, bias, charge]
            z = [float(row["z_nm"]) for row in here]

            def column(rows: list[dict[str, str]], name: str) -> list[float]:
                return [float(row[name]) for row in rows]

            whole = column(here, "F_pN")
            parts = {
                "whole": {
                    "reference": whole,
                    "O1": column(there, "O1_pN"),
                    "O2": column(there, "O2_pN"),
                }
            }
            if bias == 50:
                flow = column(solved[ratio, 50, 0], "F_pN")
                parts["flow"] = {
                    "reference": flow,
                    "O1": column(there, "flow_O1_pN"),
                    "O2": column(there, "flow_O2_pN"),
                }
                if charge:
                    added = [a - b for a, b in zip(whole, flow, strict=True)]
                    own = column(there, "charge_pN")
                    parts["charge"] = {"reference": added, "O1": own, "O2": own}
            sets.append(
                {
                    "ratio": ratio,
                    "bias_mV": bias,
                    "charge_e": charge,
                    "z_nm": z,
                    "parts": {
                        part: {
                            name: {
                                "force_pN": [exact(v) for v in force],
                                "landscape_kT": [exact(v) for v in landscape(z, force)],
                            }
                            for name, force in found.items()
                        }
                        for part, found in parts.items()
                    },
                }
            )
    marks = [
        {
            "route": row["route"],
            "ratio": float(row["ratio"]),
            "bias_mV": int(row["bias_mV"]),
            "charge_e": int(row["charge_e"]),
            **{
                key: exact(float(row[key]))
                for key in ("reference_step_kT", "route_step_kT", "difference_kT", "mark_kT")
            },
            "state": row["L1"],
        }
        for row in reader.csv(SPIKES["3"], "results/marks-landscape.csv")
    ]
    return {"lumen_nm": [-6.5, 6.5], "marks": marks, "sets": sets}
