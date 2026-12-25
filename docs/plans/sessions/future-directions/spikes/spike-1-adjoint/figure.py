"""Draw the sensitivity along the wall from ``results/reported-wall-*.json``.

uv run python figure.py
"""

from __future__ import annotations

import json

import kit
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

SURFACE, INK, SECOND_INK, GRID = "#ffffff", "#191919", "#666666", "#efefef"
STYLE = {
    "0.1M+100mV": ("0.1 M, +100 mV", "#257de0", "-"),
    "0.1M-100mV": ("0.1 M, \N{MINUS SIGN}100 mV", "#f47230", "--"),
    "1M+100mV": ("1 M, +100 mV", "#00b894", "-."),
}
PANELS = (
    ("I", "per_C_m2_per_nm", 1e12, "dI/d$\\sigma$, pA per C/m² per nm of wall"),
    ("I", "per_nm_of_normal_displacement_per_nm", 1e12, "dI/dn, pA per nm per nm of wall"),
    ("Q", "per_C_m2_per_nm", 1e18, "dQ/d$\\sigma$, 10⁻¹⁸ m³/s per C/m² per nm"),
    ("Q", "per_nm_of_normal_displacement_per_nm", 1e18, "dQ/dn, 10⁻¹⁸ m³/s per nm per nm"),
)


def main() -> None:
    """Draw four panels, one a quantity and a cause, with the three states in each."""
    records = {
        state: json.loads((kit.RESULTS / f"reported-wall-{state}.json").read_text())
        for state in STYLE
    }
    figure, axes = plt.subplots(2, 2, figsize=(9.0, 6.4), sharex=True, facecolor=SURFACE)
    for axis, (quantity, cause, scale, title) in zip(axes.flat, PANELS, strict=True):
        inner = []
        for state, (label, colour, dash) in STYLE.items():
            z = np.array(records[state]["z_nm"])
            values = np.array(records[state][quantity][cause]) * scale
            axis.plot(z, values, color=colour, linestyle=dash, linewidth=2.0, label=label)
            inner.append(values[np.abs(z) < 2.93])
        low, high = min(each.min() for each in inner), max(each.max() for each in inner)
        margin = 0.08 * (high - low)
        axis.set_ylim(low - margin, high + margin)
        axis.axhline(0.0, color=SECOND_INK, linewidth=0.8)
        axis.set_title(title, loc="left", fontsize=10, color=INK)
        axis.set_facecolor(SURFACE)
        axis.grid(axis="y", color=GRID, linewidth=0.8)
        axis.set_axisbelow(True)
        axis.tick_params(colors=SECOND_INK, labelsize=9, length=0)
        for side in ("top", "right", "left"):
            axis.spines[side].set_visible(False)
        axis.spines["bottom"].set_color(GRID)
    for axis in axes[1]:
        axis.set_xlabel("z along the wall, nm (cis at +3)", fontsize=9, color=SECOND_INK)
    handles, names = axes[0, 0].get_legend_handles_labels()
    figure.legend(
        handles, names, loc="upper left", ncols=3, frameon=False, fontsize=9, labelcolor=INK
    )
    figure.tight_layout(rect=(0.0, 0.0, 1.0, 0.95))
    figure.savefig(kit.RESULTS / "wall-sensitivity.png", dpi=160, facecolor=SURFACE)


if __name__ == "__main__":
    main()
