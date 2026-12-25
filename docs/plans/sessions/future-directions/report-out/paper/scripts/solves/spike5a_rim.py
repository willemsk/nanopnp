"""Solve the consistent model at rest on Spike 5a's K1 or K2, for 5a-a and 5a-b.

Run from a worktree at b7869d9 after ``uv sync --frozen --all-extras``::

    uv run --frozen --with-editable <spike>/extension python <this file> k1

It takes the fourth level, with 0.025 nm at the wall, at 0.1 M and zero bias, and keeps the force
out of equilibrium of the spike's ``after_check.py`` around the rim of the *cis* mouth, with the
permittivity along r at the lumen's centre.
"""

from __future__ import annotations

import csv
import sys

import numpy as np
from fields import CACHE, SPIKES, Tally, begin, grid, mesh_arrays, on_grid


def main(case: str) -> None:
    """Solve one case and keep what both figures draw."""
    worktree = begin("b7869d9")
    folder = worktree / SPIKES / "spike-5a-consistent-pair"
    sys.path.insert(0, str(folder / "scripts"))
    import ngsolve as ngs
    from after_check import _forces, _stored, source_of
    from lab import Task, timed, write_points

    from nanopnp.physics.registry import transport_model

    task, work = Task(case, 0.1, "level4", "C"), CACHE / "solves"
    with Tally(f"5a-b, the consistent model at rest on {case}"):
        points, _, _ = timed(task, work)
        write_points(points, work / "records" / f"{task.name}.json")
        found = source_of(task, [work])
        solution = _stored(task, [work])
        mesh = solution.space.mesh
        force, _ = _forces(solution)
        size = ngs.sqrt(ngs.InnerProduct(force, force))
        r, z = grid((1.7, 2.3, 480), (2.7, 3.3, 480))
        kept = {"r": r, "z": z, "force": on_grid(mesh, size, r, z)}
        model = transport_model(solution)
        functions = {each.name: solution.component(each.name) for each in model.fields}
        fluid = model.coefficients(
            model.concentration_variables(functions), solution.wall_distance_nm
        ).relative_permittivity()
        across = grid((1.5, 2.3, 1600), (0.0, 0.002, 1))[0]
        kept |= {
            "across": across,
            "fluid": on_grid(mesh, fluid, across, np.array([0.001])),
        }
        if solution.solid_fraction is not None:
            kept["solid_fraction"] = on_grid(
                mesh, ngs.CF(solution.solid_fraction), across, np.array([0.001])
            )
        kept |= mesh_arrays(mesh)
    with (folder / "results" / "after-check-source.csv").open(encoding="utf-8") as stream:
        recorded = next(
            row
            for row in csv.DictReader(stream)
            if (row["case"], row["concentration_M"], row["mesh"], row["model"])
            == (case, "0.1", "level4", "C")
        )
    for name in ("norm of the force out of equilibrium", "share within 0.05 nm of a rim"):
        sys.stderr.write(f"{name}: {found[name]:.6g}, recorded {recorded[name]}\n")
        kept[name] = np.array(found[name])
    np.savez_compressed(CACHE / f"spike5a-{case}.npz", **kept)


if __name__ == "__main__":
    main(sys.argv[1])
