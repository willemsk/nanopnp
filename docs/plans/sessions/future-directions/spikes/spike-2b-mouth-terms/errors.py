"""Each model's error in value against the 2D reference, which enters no mark.

Apart from ``score.py``, which the brief changes for six things alone. Run from the repository's
root, after ``score.py``'s inputs exist::

    uv run python <folder>/errors.py
"""

from __future__ import annotations

import logging

import numpy as np
import score

log = logging.getLogger("errors")

NAMES = ("V0", *score.VARIANTS)


def table_of(table: score.Table, within: score.Flags) -> list[str]:
    """Return the errors as Markdown: ln(model/reference), and the absolute error on t+."""
    lines = [
        "| Model | Observable | Designs | Median | Median magnitude | 95th percentile of the "
        "magnitude | Least | Greatest | Too high | More than 20 % off |",
        "|" + "---|" * 10,
    ]
    for name in NAMES:
        for observable in ("G", "t+", "Q"):
            chosen = score.compared(table, observable, within)
            model, truth = (
                values[observable][chosen] for values in (table.models[name], table.reference)
            )
            high = float(np.mean(model > truth))
            ratio = model / truth
            usable = ratio > 0.0
            if usable.any():
                error = np.log(ratio[usable])
                size = np.abs(error)
                shown = [
                    f"{np.median(error):+.3f}",
                    f"{np.median(size):.3f}",
                    f"{np.percentile(size, 95):.3f}",
                    f"{error.min():+.3f}",
                    f"{error.max():+.3f}",
                ]
                off = f"{np.mean(np.abs(ratio - 1.0) > 0.2):.0%}"
            else:
                shown, off = ["—"] * 5, "—"
            lost = int((~usable).sum())
            count = f"{int(chosen.sum())}" + (f" ({lost} of the other sign)" if lost else "")
            lines.append(
                f"| {name} | {observable} | {count} | {' | '.join(shown)} | {high:.0%} | {off} |"
            )
        chosen = score.compared(table, "t+", within)
        gap = np.abs(table.models[name]["t+"][chosen] - table.reference["t+"][chosen])
        lines.append(
            f"| {name} | t+, absolute | {gap.size} | — | {np.median(gap):.3f} | "
            f"{np.percentile(gap, 95):.3f} | — | {gap.max():.3f} | — | — |"
        )
    return lines


def main() -> None:
    """Print the errors on both ranges and on the block outside, against both references."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    for against in score.REFERENCES:
        table, block = score.load(against), score.load(against, "block")
        for title, chosen, within in (
            ("The whole set", table, np.ones_like(table.feasible)),
            ("Radii of 1 nm and above", table, table.radius_nm >= 1.0),
            ("The block outside", block, np.ones_like(block.feasible)),
        ):
            lines = table_of(chosen, within)
            log.info("## %s, against the %s reference\n\n%s\n", title, against, "\n".join(lines))


if __name__ == "__main__":
    main()
