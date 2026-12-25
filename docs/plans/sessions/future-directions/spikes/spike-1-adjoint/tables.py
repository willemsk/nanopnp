"""Print the report's tables, in Markdown, from the records in ``results/``.

uv run python tables.py
"""

from __future__ import annotations

import json
from typing import Any

import kit
from kit import CHARGES, PARAMETERS, QUANTITIES, SHAPES, STATES

UNITS = {"I": (1e12, "pA"), "I_Na": (1e12, "pA"), "Q": (1e18, "10⁻¹⁸ m³/s")}


def read(name: str) -> dict[str, Any]:
    """Return one record of ``results/``."""
    found: dict[str, Any] = json.loads((kit.RESULTS / f"{name}.json").read_text())
    return found


def row(cells: list[str]) -> str:
    """Return one line of a table."""
    return "| " + " | ".join(cells) + " |"


def table(head: list[str], lines: list[list[str]]) -> None:
    """Print one table."""
    print(row(head))
    print("|" + "---|" * len(head))
    for line in lines:
        print(row(line))
    print()


def gradients() -> None:
    """Print each gradient, the finer mesh's difference and the chain's share."""
    for state in STATES:
        working, finer = (
            read(f"reported-gradients-{state}-{size}") for size in ("working", "finer")
        )
        lines = []
        for name in PARAMETERS:
            line = [f"`{name}`"]
            for quantity in QUANTITIES:
                scale, _ = UNITS[quantity]
                one = working[quantity]["gradient"][name]
                two = finer[quantity]["gradient"][name]
                line.append(f"{one * scale:.5g} ({(two - one) / abs(one) * 100:+.2f} %)")
            shares = (
                [
                    f"{working[quantity]['share_through_the_distance'][name] * 100:.2f}"
                    for quantity in ("I", "Q")
                ]
                if name in SHAPES
                else ["—", "—"]
            )
            lines.append([*line, " and ".join(shares) if name in SHAPES else "none"])
        print(f"**{state}**\n")
        table(
            [
                "Parameter",
                "`I`, pA",
                "`I_Na`, pA",
                "`Q`, 10⁻¹⁸ m³/s",
                "Chain's share of `I` and `Q`, %",
            ],
            lines,
        )


def compact() -> None:
    """Print I's and Q's gradients at the three states, and the chain's share of each shape's."""
    lines, shares = [], []
    for name in PARAMETERS:
        line, share = [f"`{name}`"], [f"`{name}`"]
        for quantity in ("I", "Q"):
            scale, _ = UNITS[quantity]
            for state in STATES:
                working, finer = (
                    read(f"reported-gradients-{state}-{size}")[quantity]
                    for size in ("working", "finer")
                )
                one, two = working["gradient"][name], finer["gradient"][name]
                line.append(f"{one * scale:.4g} ({(two - one) / abs(one) * 100:+.2f} %)")
                if name in SHAPES:
                    share.append(f"{working['share_through_the_distance'][name] * 100:.2f}")
        lines.append(line)
        if name in SHAPES:
            shares.append(share)
    head = [f"`{quantity}`, {state}" for quantity in ("I", "Q") for state in STATES]
    table(["Parameter", *head], lines)
    table(["Share through the distance, %", *head], shares)


def quotient() -> None:
    """Print what a difference of I across two fresh meshes gives for its slope in the radius."""
    pair = read("reported-fresh-working-1.99-2.01")
    current = {
        1.98: read("marks-m1-s1--0.02")["values"]["I"],
        1.99: pair["1.99"]["values"]["I"],
        2.0: read("marks-m1-s1-0")["values"]["I"],
        2.01: pair["2.01"]["values"]["I"],
        2.02: read("marks-m1-s1-0.02")["values"]["I"],
    }
    gradient = read("marks-taylor-0.1M+100mV-s1")["quantities"]["I"]["gradient"]
    lines = []
    for low, high, kind in (
        (2.0, 2.02, "one-sided, outwards"),
        (1.98, 2.0, "one-sided, inwards"),
        (1.99, 2.01, "centred"),
        (1.98, 2.02, "centred, 0.04 nm apart"),
    ):
        slope = (current[high] - current[low]) / (high - low)
        lines.append(
            [
                f"{low:.2f} and {high:.2f}",
                kind,
                f"{slope * 1e12:.2f}",
                f"{(slope - gradient) / gradient * 100:+.2f} %",
            ]
        )
    table(["Radii, nm", "Quotient", "pA/nm", "Against the adjoint gradient"], lines)


def taylor() -> None:
    """Print each direction's gradient error and least counted order."""
    for kind, names in (
        ("C1", (*CHARGES, "charge combination")),
        ("S1", (*SHAPES, "shape combination")),
    ):
        lines = []
        for name in names:
            line = [f"`{name}`" if len(name) == 2 else name]
            for state in STATES:
                record = read(f"marks-taylor-{state}-{name.replace(' ', '_')}")["quantities"]
                line.append(
                    ", ".join(
                        f"{record[quantity]['error']:.0e}".replace("e-0", "e-")
                        for quantity in QUANTITIES
                    )
                )
            lines.append(line)
        print(f"**{kind}**\n")
        table(["Direction", *STATES], lines)


def reach() -> None:
    """Print where each gate first fails, and the deformed mesh against a fresh one."""
    lines = []
    for size in ("working", "coarse"):
        for name in ("s1", "s3", "s4"):
            for sign in "+-":
                first = read(f"reported-reach-{size}-{name}-{sign}")["first_failure_nm"]
                lines.append(
                    [
                        size,
                        f"`{name}`, {'outwards' if sign == '+' else 'inwards'}",
                        "; ".join(f"{gate} at {value:g}" for gate, value in first.items())
                        or "none up to 1 nm",
                    ]
                )
    table(["Mesh", "Direction", "First failure of each gate, nm"], lines)
    for size in ("working", "coarse"):
        fresh: dict[str, Any] = {}
        for path in kit.RESULTS.glob(f"reported-fresh-{size}-*.json"):
            fresh |= {
                float(key): value
                for key, value in json.loads(path.read_text()).items()
                if key != "commit"
            }
        lines = []
        for sign in "-+":
            for each in read(f"reported-reach-{size}-s1-{sign}")["rows"]:
                amplitude = each["amplitude_nm"]
                other = fresh[round(2.0 + amplitude, 2)]["values"]["I"]
                moved = each.get("values", {}).get("I")
                lines.append(
                    (
                        amplitude,
                        [
                            f"{amplitude:+.2f}",
                            f"{each['min_sicn']:.2f}",
                            f"{each['min_gamma']:.2f}",
                            f"{other * 1e12:.3f}",
                            "—" if moved is None else f"{(moved - other) / other:+.1e}",
                        ],
                    )
                )
        print(f"**{size}**\n")
        table(
            [
                "`s1`, nm",
                "Least SICN",
                "Least gamma",
                "`I` on a fresh mesh, pA",
                "Deformed less fresh",
            ],
            [line for _, line in sorted(lines, key=lambda item: item[0])],
        )


HEAD = """# Spike 1 — the long tables

Printed by `tables.py` from the records beside this file. In the gradients a bracket gives the finer
mesh's difference. In the errors the three numbers are `I`, `I_Na` and `Q`.
"""

if __name__ == "__main__":
    print(HEAD)
    compact()
    quotient()
    taylor()
    gradients()
    reach()
