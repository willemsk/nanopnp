"""The tables of Spike 1: the gradient's errors, the fresh meshes and the wall's sensitivity."""

from __future__ import annotations

import re
from typing import Any

import numpy as np
from registry import exact, table
from sources import CHECKS, SPIKES, Reader, stated

STATES = ("0.1M+100mV", "0.1M-100mV", "1M+100mV")
CHECK = "spike-1-adjoint/check.md"
OFFSETS_NM = (-0.2, -0.1, -0.05, -0.02, 0.0, 0.02, 0.05, 0.1, 0.2)


@table("S1-1")
def gradient_errors(reader: Reader) -> dict[str, Any]:
    """Return the error of every combination of state, direction and quantity of C1 and S1.

    ``worst`` is the largest, with the check's own number for it against the derivative itself.
    """
    marks = reader.json(SPIKES["1"], "results/marks.json")["marks"]
    brief = reader.text(SPIKES["1"], "brief.md")
    for mark in ("C1", "S1"):
        stated(brief, rf"\| {mark} \|[^|]*\|[^|]*\|[^|]*\|[^|]*; at most 10⁻⁶ \|")
    rows = []
    for mark in ("C1", "S1"):
        for name, error in marks[mark]["errors"].items():
            state, direction, quantity = name.split(", ")
            rows.append(
                {
                    "mark": mark,
                    "state": state,
                    "direction": direction,
                    "quantity": quantity,
                    "error": exact(error),
                }
            )
    # The check states this of one combination, which has to be the worst of the table.
    text = " ".join(reader.text(CHECKS, CHECK).split())
    found = re.search(
        r"`(\w+)` along `(\w+)` at ([\d.]+) M is the one combination .*?"
        r"Against the derivative itself the error is ([\d.]+) . 10⁻⁷",
        text,
    )
    worst = max(rows, key=lambda row: row["error"])
    named = (worst["quantity"], worst["direction"], worst["state"][:4])
    if found is None or (found[1], found[2], f"{found[3]}M") != named:
        raise ValueError("The check speaks of another combination than the table's worst.")
    against = float(f"{found[4]}e-7")
    return {
        "bound": 1.0e-6,
        "rows": rows,
        "worst": {**worst, "against_derivative": against},
    }


@table("S1-2")
def fresh_meshes(reader: Reader) -> dict[str, Any]:
    """Return the current on nine fresh meshes along each shape, its fit and the tangent.

    ``check`` holds what the independent check says of the thickness: the gap by a cubic fit and the
    mark's resolution there.
    """
    origin = SPIKES["1"]
    fits = reader.json(origin, "results/marks.json")["marks"]["M1"]["fits"]
    base = "results/reported-gradients-0.1M+100mV-working.json"
    gradients = reader.json(origin, base)["I"]["gradient"]
    panels = []
    for name in ("s1", "s5"):
        found = []
        for offset in OFFSETS_NM:
            shape = name if offset else "s1"  # both share the base, which is s1's file
            record = reader.json(origin, f"results/marks-m1-{shape}-{offset:g}.json")
            found.append((record["offset_nm"], record["values"]["I"]))
        x = np.array([each[0] for each in found])
        current = np.array([each[1] for each in found])
        origin_A = float(current[len(found) // 2])
        design = np.stack([np.ones_like(x), x, x**2], axis=1)
        a, b, c = np.linalg.lstsq(design, current / abs(origin_A), rcond=None)[0] * abs(origin_A)
        fit = fits[f"I along {name}"]
        if abs(b / fit["slope"] - 1.0) > 1e-9:
            raise ValueError(f"The fit along {name} is not the mark's.")
        along = np.linspace(-0.2, 0.2, 41)
        gradient = gradients[name]
        panels.append(
            {
                "parameter": name,
                "gradient_pA_nm": exact(1e12 * gradient),
                "slope_pA_nm": exact(1e12 * b),
                "apart_percent": exact(100.0 * fit["apart"]),
                "base_pA": exact(1e12 * origin_A),
                "points": [
                    {"offset_nm": float(o), "current_pA": exact(1e12 * (v - origin_A))}
                    for o, v in zip(x, current, strict=True)
                ],
                "fit": {
                    "offset_nm": [exact(o) for o in along],
                    "current_pA": [exact(1e12 * (a - origin_A + b * o + c * o * o)) for o in along],
                },
                "tangent_pA": [exact(1e12 * gradient * o) for o in (-0.2, 0.2)],
            }
        )
    text = " ".join(reader.text(CHECKS, CHECK).split())
    said = re.search(
        r"a cubic fit gives ([\d.]+) % for `I` .*?so M1 resolves `s5` to about ([\d.]+) %", text
    )
    if said is None:
        raise ValueError("The check does not state the thickness's gap by a cubic fit.")
    check = {"parameter": "s5", "cubic_percent": float(said[1]), "about_percent": float(said[2])}
    bound = stated(reader.text(origin, "brief.md"), r"\| M1 \|.*?Within (\d+) % of the slope")
    return {"bound_percent": float(bound[1]), "panels": panels, "check": check}


CURVES = {
    "displacement": (
        "per_nm_of_normal_displacement_per_nm",
        "absolute_shape_share_within_0.5_nm_of_a_rim",
    ),
    "charge": ("per_C_m2_per_nm", "charge_share_within_0.5_nm_of_a_rim"),
}


@table("I1-1")
def wall_sensitivity(reader: Reader) -> dict[str, Any]:
    """Return both curves along the wall for each state and quantity, with the rims' shares."""
    sets, z = [], None
    for state in STATES:
        record = reader.json(SPIKES["1"], f"results/reported-wall-{state}.json")
        here = [exact(v) for v in record["z_nm"]]
        if z not in (None, here):
            raise ValueError("Two states have other nodes on the wall.")
        z = here
        for quantity in ("I", "Q"):
            for parameter, (curve, share) in CURVES.items():
                sets.append(
                    {
                        "state": state,
                        "quantity": quantity,
                        "parameter": parameter,
                        "share_near_rims": exact(record[quantity][share]),
                        "values": [exact(v) for v in record[quantity][curve]],
                    }
                )
    share = exact(record["wall_share_within_0.5_nm_of_a_rim"])
    return {"z_nm": z, "wall_share_near_rims": share, "sets": sets}
