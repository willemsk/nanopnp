"""Draw Spike 5c's two figures from ``results/buffer/``: the pH along the axis, and the scan."""

from __future__ import annotations

import csv
import json
from typing import TYPE_CHECKING

from lab import ACETATE, RESULTS

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from matplotlib.axes import Axes

INK, SECOND, GRID = "#191919", "#666666", "#e4e4e4"

LINES = {
    "Bf": ("Reduction (Bf)", "#257de0", "-", 2.0),
    "s=1": ("Published rate (s = 1)", "#f47230", "-", 2.0),
    "s=0": ("Uncoupled (s = 0)", "#00b894", "-", 2.0),
}
"""Each curve's label, colour and line, in a fixed order."""

LENGTHS = {"6": ("#257de0", "o"), "13": ("#f47230", "s"), "30": ("#00b894", "^")}


def _finish(axes: Axes, title: str) -> None:
    axes.set_title(title, fontsize=9, color=INK, loc="left")
    axes.grid(axis="y", color=GRID, linewidth=0.8)
    axes.set_axisbelow(True)
    axes.tick_params(colors=SECOND, labelsize=8, length=0)
    for side in ("top", "right", "left"):
        axes.spines[side].set_visible(False)
    axes.spines["bottom"].set_color(GRID)


def _profiles(label: str) -> tuple[Mapping[str, Mapping[str, Sequence[float]]], float]:
    record = json.loads((RESULTS / "buffer" / f"limit-{ACETATE}-{label}.json").read_text("utf-8"))
    return record["profiles"], float(record["axis_half_nm"])


def main() -> None:
    """Write ``results/axis-pH.png`` and ``results/length.png``."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    figure, panels = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for axes, (label, title) in zip(
        panels, (("plus100mV", "+100 mV"), ("minus100mV", "\N{MINUS SIGN}100 mV")), strict=True
    ):
        profiles, half = _profiles(label)
        z = np.linspace(-half, half, len(profiles["Bf"]["axis"]))
        axes.axvspan(-3.0, 3.0, color="#f4f4f4", zorder=0)
        for name, (shown, colour, style, width) in LINES.items():
            axes.plot(
                z,
                profiles[name]["axis"],
                color=colour,
                linestyle=style,
                linewidth=width,
                label=shown,
            )
        _finish(axes, f"Acetate-like buffer, {title}")
        axes.set_xlabel("Position along the axis (nm); membrane shaded", fontsize=8, color=SECOND)
    panels[0].set_ylabel("pH, as \N{MINUS SIGN}log$_{10}$ of H⁺", fontsize=8, color=SECOND)
    handles, labels = panels[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="upper center", ncols=3, frameon=False, fontsize=8)
    figure.tight_layout(rect=(0, 0, 1, 0.92))
    figure.savefig(RESULTS / "axis-pH.png", dpi=200)
    plt.close(figure)

    figure, axes = plt.subplots(figsize=(5.2, 3.4))
    for length, (colour, marker) in LENGTHS.items():
        with (RESULTS / "buffer" / f"length-{length}nm.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        biases = [1000.0 * float(row["bias_V"]) for row in rows]
        gaps = [float(row["axis_pH_gap"]) for row in rows]
        axes.plot(
            biases,
            gaps,
            color=colour,
            marker=marker,
            markersize=8,
            markeredgecolor="white",
            linewidth=2,
        )
        axes.annotate(
            f"{length} nm",
            (biases[-1], gaps[-1]),
            xytext=(7, 0),
            textcoords="offset points",
            fontsize=8,
            color=INK,
            va="center",
        )
    axes.axhline(0.1, color=SECOND, linewidth=1.2, linestyle=(0, (6, 4)), zorder=1)
    axes.text(26, 0.103, "The brief's 0.1", fontsize=8, color=SECOND, va="bottom")
    axes.set_ylim(bottom=0.0)
    axes.set_xlim(20, 165)
    _finish(axes, "F4 at the published rate against the reduction")
    axes.set_xlabel("Bias (mV)", fontsize=8, color=SECOND)
    axes.set_ylabel("Largest pH difference on the axis", fontsize=8, color=SECOND)
    figure.tight_layout()
    figure.savefig(RESULTS / "length.png", dpi=200)
    plt.close(figure)


if __name__ == "__main__":
    main()
