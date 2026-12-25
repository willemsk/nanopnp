"""The design set of Spike 2b: the factorial, the block outside and the sweeps' stepping stones.

Spike 2's ``spike2/rom.py`` holds the old set's levels; everything else of it is used unchanged.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPIKE2 = HERE / "spike2"
RESULTS = HERE / "results"
sys.path.append(str(SPIKE2))  # last, so that this folder's score.py and reference.py come first

import rom  # noqa: E402

# The factorial of the brief, 360 designs.
CONCENTRATIONS_M = (0.02, 0.06, 0.2, 0.6)
RADII_NM = (0.6, 0.85, 1.5, 2.5, 4.0, 5.0)
THICKNESSES_NM = (5.0, 8.0, 12.0)
CHARGES_C_M2 = (-0.1, -0.06, -0.02, 0.0, 0.02)

# The block outside, 48 designs that enter no cell and no mark of the two ranges.
BLOCK_CONCENTRATIONS_M = (0.06, 0.2)
BLOCK_RADII_NM = (1.5, 2.5, 4.0)
BLOCK_CHARGES_C_M2 = {
    20.0: (-0.15, *CHARGES_C_M2),
    5.0: (-0.15,),
    12.0: (-0.15,),
}

# Solved on the way and not scored: below 1 nm always, in a wider pore where its sweep aborts.
NARROW_NM = 1.0
STEPPING_STONES_C_M2 = (-0.04, -0.05, -0.07, -0.08, -0.09)
BLOCK_STONES_C_M2 = (-0.125,)
BLOCK_FINE_STONES_C_M2 = (*(-0.01 * step for step in range(1, 15)), 0.01)

# The thickness that replaces one whose mouth's seam is named an electrode, by concentration,
# radius and thickness; reference.py mouths finds which, and none is needed where it is empty.
RAISED_NM: dict[tuple[float, float, float], float] = {}


def thickness_nm(concentration_M: float, radius_nm: float, level_nm: float) -> float:
    """Return the thickness solved for one level, raised where the seam's check asks for it."""
    return RAISED_NM.get((concentration_M, radius_nm, level_nm), level_nm)


def factorial() -> list[rom.Design]:
    """Return the 360 designs of the factorial."""
    levels = itertools.product(CONCENTRATIONS_M, RADII_NM, THICKNESSES_NM, CHARGES_C_M2)
    return [rom.Design(c, r, thickness_nm(c, r, level), q) for c, r, level, q in levels]


def block() -> list[rom.Design]:
    """Return the 48 designs of the block outside."""
    levels = itertools.product(BLOCK_CONCENTRATIONS_M, BLOCK_RADII_NM, BLOCK_CHARGES_C_M2.items())
    return [
        rom.Design(c, r, thickness_nm(c, r, level), charge)
        for c, r, (level, charges) in levels
        for charge in charges
    ]
