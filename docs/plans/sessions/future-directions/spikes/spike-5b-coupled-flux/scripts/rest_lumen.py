"""Compare S's flow at rest with C+'s over the whole fluid and over the lumen alone, on K1.

A diagnosis made after the marks, which changes none of them: the brief's prototype gave a smaller
ratio than R1's, and this shows that its norm was the lumen's. It solves each state again.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from lab import RESULTS, Setup, Walk, require_one_thread, solution_of, store_of
from run import SALTS_M
from score import write_table

from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import transport_model


def rest_norms(setup: Setup, work: Path) -> tuple[float, float]:
    """Return the velocity's norm at zero bias over the whole fluid and over the lumen."""
    import ngsolve as ngs

    point = Walk(setup, store_of(setup, work), measure=False).solve(None, bias_V=0.0)
    assert point.result is not None
    solution = solution_of(point.result)
    mesh, velocity = solution.space.mesh, solution.velocity
    squared = ngs.InnerProduct(velocity, velocity)
    whole, lumen = (
        AXISYMMETRIC.integrate(squared, mesh, definedon=mesh.Materials(region)) ** 0.5
        for region in (transport_model(solution).fluid, "electrolyte")
    )
    return whole, lumen


def main() -> None:
    """Write ``results/rest-lumen.csv``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, required=True)
    given = parser.parse_args()
    require_one_thread()
    logging.basicConfig(level=logging.WARNING)
    rows = []
    for salt in SALTS_M:
        for mesh in ("working", "level3", "level4"):
            ours, diagonal = (
                rest_norms(Setup("k1", salt, mesh, model), given.work) for model in ("S", "C+")
            )
            rows.append(
                {
                    "concentration_M": salt,
                    "mesh": mesh,
                    "S over C+, whole fluid": ours[0] / diagonal[0],
                    "S over C+, lumen": ours[1] / diagonal[1],
                }
            )
    write_table(rows, RESULTS / "rest-lumen.csv")


if __name__ == "__main__":
    main()
