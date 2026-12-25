"""The directions of the Taylor tests: each parameter alone, and one drawn combination a kind.

``uv run python directions.py`` draws the weights and writes ``directions.json``; it was run once,
before any mark, and the file is what every script reads.
"""

from __future__ import annotations

import json
import math

import numpy as np
from kit import CHARGES, HERE, SHAPES

SEED = 1
FILE = HERE / "directions.json"
COMBINATIONS = {"shape combination": SHAPES, "charge combination": CHARGES}


def draw() -> dict[str, dict[str, float]]:
    """Return the two combinations' weights, uniform on [-1, 1] from one seeded stream."""
    stream = np.random.default_rng(SEED)
    return {
        kind: dict(zip(names, stream.uniform(-1.0, 1.0, len(names)).tolist(), strict=True))
        for kind, names in COMBINATIONS.items()
    }


def unit(weights: dict[str, float]) -> dict[str, float]:
    """Return the direction of unit size in the parameters' scales."""
    size = math.sqrt(sum(value * value for value in weights.values()))
    return {name: value / size for name, value in weights.items()}


def read(kind: str) -> dict[str, dict[str, float]]:
    """Return the directions of ``shape`` or ``charge``, by name: each alone, then the drawn one."""
    names = SHAPES if kind == "shape" else CHARGES
    combination = f"{kind} combination"
    drawn = json.loads(FILE.read_text())[combination]
    return {**{name: {name: 1.0} for name in names}, combination: unit(drawn)}


if __name__ == "__main__":
    FILE.write_text(json.dumps(draw(), indent=1) + "\n")
