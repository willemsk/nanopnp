"""The tables of Spike 4: the calibration, the cost, the wall and the classes of its verdict."""

from __future__ import annotations

from typing import Any

from registry import exact, table
from sources import SPIKES, Reader, markdown_table, stated

ANALYSIS = "results/analysis"
MODELS = ("M", "O")
SALTS = {"b1": 1.0, "b01": 0.1}
"""The files' names of the two concentrations, in mol/kg."""
PROPERTIES = {
    "density": "Density",
    "D Na+": "`D` of each ion",
    "D Cl-": "`D` of each ion",
    "conductivity": "Conductivity",
    "transport number": "Transport number",
    "permittivity": "Permittivity",
}
"""Each property's name in the files, with how the brief's table of bands names it."""
BANDS = "**The calibration, each model at each concentration, against the targets.**"
"""The line of the brief that stands over its table of bands."""
COSTS = {"state point": "state point_h", "friction": "friction_h"}
WALLS = {"W1": "W1", "W2p": "W2\N{PRIME}", "W2": "W2"}
"""The files' names of the three walls, and the brief's."""
REGISTERED = "**"
"""What sets the registered distance apart in the report's table: it alone is in bold."""


def files(reader: Reader, kind: str) -> dict[str, Any]:
    """Return one kind of result for both models."""
    return {name: reader.json(SPIKES["4"], f"{ANALYSIS}/{kind}-{name}.json") for name in MODELS}


def banded(reader: Reader) -> dict[str, dict[float, str]]:
    """Return the registered band of each property at each concentration, as the brief prints it."""
    # An earlier table of the brief, of the errors that a cost aims at, has the same first header.
    _, _, text = reader.text(SPIKES["4"], "brief.md").partition(BANDS)
    _, rows = markdown_table(text, "Property")
    found: dict[str, dict[float, str]] = {}
    for name, start in PROPERTIES.items():
        (said,) = (cells[1] for cells in rows if cells[0].startswith(start))
        # A band stands once for both concentrations, or once for each with its concentration.
        parts = [part.partition(" at ") for part in said.split(", ")]
        found[name] = {
            salt: band
            for salt in SALTS.values()
            for band, _, at in parts
            if at in ("", f"{salt:g} mol/kg")
        }
    return found


@table("S4-1")
def calibration(reader: Reader) -> dict[str, Any]:
    """Return each property's difference from its target over its band, with two standard errors."""
    found, bands = files(reader, "calibration"), banded(reader)
    rows = []
    for name in PROPERTIES:
        for key, salt in SALTS.items():
            for model in MODELS:
                mark = found[model]["marks"].get(f"{name}, {key}")
                if mark is None:
                    continue
                rows.append(
                    {
                        "property": name,
                        "concentration_mol_kg": salt,
                        "model": model,
                        "off": exact((mark["value"] - mark["target"]) / mark["band"]),
                        "bar": exact(2 * mark["se"] / mark["band"]),
                        "band": bands[name][salt],
                        "mark": mark["mark"],
                    }
                )
    return {"classes": {name: each["class"] for name, each in found.items()}, "rows": rows}


@table("S4-2")
def costs(reader: Reader) -> dict[str, Any]:
    """Return the T4-hours of a state point and of the friction share, with their ranges."""
    found = files(reader, "cost")
    brief = reader.text(SPIKES["4"], "brief.md")
    low, high = map(float, stated(brief, r"between ([\d.]+) and ([\d.]+) of its value").groups())
    limits = stated(brief, r"\*\*cheap\*\* at (\d+) T4-hours or less, \*\*rentable\*\* up to (\d+)")
    rows = []
    for item, hours in COSTS.items():
        for key, salt in SALTS.items():
            for model in MODELS:
                value = found[model][key][hours]
                rows.append(
                    {
                        "item": item,
                        "concentration_mol_kg": salt,
                        "model": model,
                        "hours": exact(value),
                        "low": exact(low * value),
                        "high": exact(high * value),
                        "class": found[model][key][item],
                    }
                )
    return {"limits": [int(each) for each in limits.groups()], "rows": rows}


@table("S4-3")
def wall(reader: Reader) -> dict[str, Any]:
    """Return the compensated share of the three walls, and the distortion against the distance."""
    found = reader.json(SPIKES["4"], f"{ANALYSIS}/wall.json")
    report = reader.text(SPIKES["4"], "report.md")
    brief = reader.text(SPIKES["4"], "brief.md")
    _, variants = markdown_table(report, "Variant")
    walls = []
    for (key, name), cells in zip(WALLS.items(), variants, strict=True):
        sites = stated(cells[1], r"^(\d+) of (\u2212[\d.]+) e$")
        if not cells[0].startswith(f"{name},"):
            raise ValueError(f"The report's table has {cells[0]!r} in place of {name}.")
        share, error = found["share"][key]
        walls.append(
            {
                "wall": name,
                "sites": int(sites[1]),
                "charge_e": float(sites[2].replace("\u2212", "-")),
                "share": exact(share),
                "error": exact(error),
                "replicas": [exact(each) for each in found["each replica"][key]],
            }
        )

    # The distortion at a distance sums both profiles up to it, so the curve is a running sum.
    counted = {key: 0.0 for key in ("W1", "W2p")}
    curve = []
    for row in reader.csv(SPIKES["4"], f"{ANALYSIS}/wall-profiles.csv"):
        for key in counted:
            counted[key] += float(row[f"Na+ {key}"]) - float(row[f"Cl- {key}"])
        # The first distance drawn is the report's first, which lies between two of the profile's.
        if 0.44 < (at := float(row["distance_nm"])) <= 1.5:
            curve.append({"nm": at, "distortion": exact(counted["W1"] / counted["W2p"] - 1)})

    head, (drawn, classes) = markdown_table(report, "Counted to, nm")
    marks = [
        {
            "nm": float(at),
            "distortion": value.replace("*", "").replace("+", ""),
            "class": word.replace("*", ""),
            "registered": word.startswith(REGISTERED),
        }
        for at, value, word in zip(head[1:], drawn[1:], classes[1:], strict=True)
    ]
    threshold = stated(brief, r"\*\*distorts\*\* where `\|d\| \u2212 2 SE` exceeds ([\d.]+)")
    return {
        "threshold": float(threshold[1]),
        "registered": {
            "nm": exact(found["range_nm"]),
            "distortion": exact(found["distortion"]),
            "error": exact(found["distortion_se"]),
            "class": found["verdict"],
        },
        "walls": walls,
        "curve": curve,
        "marks": marks,
    }


@table("D4-07")
def verdict(reader: Reader) -> dict[str, Any]:
    """Return the classes of the four statements, from the files that hold them."""
    cost, bands = files(reader, "cost"), files(reader, "calibration")
    report = reader.text(SPIKES["4"], "report.md")
    stated(report, r"Colab is usable unattended \(G0 passes\)")
    stated(report, r"The viscosity has no class, because its set-up mark failed")
    classes = {}
    for key, salt in SALTS.items():
        # The worse model gives a class, and one pair of words serves both costs on the slide.
        worst = {
            max((cost[m][key][hours], cost[m][key][item]) for m in MODELS)[1]
            for item, hours in COSTS.items()
        }
        if len(worst) != 1:
            raise ValueError(f"The two costs at {salt:g} mol/kg differ in class.")
        classes[f"{salt:g}"] = worst.pop()
    distorts = reader.json(SPIKES["4"], f"{ANALYSIS}/wall.json")["verdict"]
    calibrated = {name: each["class"] for name, each in bands.items()}
    return {"cost": classes, "calibration": calibrated, "wall": distorts}
