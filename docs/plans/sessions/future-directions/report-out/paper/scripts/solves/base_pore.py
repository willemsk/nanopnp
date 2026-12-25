"""Solve ePNP-NS on the base pore (case K1 of Spike 5a) at +50 mV, for G1, G2 and G3.

Run from a worktree at b7869d9 after ``uv sync --frozen --all-extras``, with the threads set to 1::

    uv run --frozen --with-editable <spike>/extension python <paper>/scripts/solves/base_pore.py 0.1

The mesh is the spike's working mesh, and the path is 0 and +50 mV.
"""

from __future__ import annotations

import sys

import numpy as np
from fields import CACHE, SPIKES, Tally, begin, grid, mesh_arrays, on_grid

BIASES_V = (0.0, 0.05)


def main(salt_M: float) -> None:
    """Solve one salt and keep its mesh and its fields."""
    worktree = begin("b7869d9")
    sys.path.insert(0, str(worktree / SPIKES / "spike-5a-consistent-pair" / "scripts"))
    import ngsolve as ngs
    from lab import Task, build_case, solution_of

    from nanopnp import Session, Store
    from nanopnp.physics.registry import transport_model

    task = Task("k1", salt_M, "working", "A", BIASES_V)
    work = CACHE / "solves"
    with Tally(f"base pore, {salt_M:g} M, 0 to +50 mV"):
        session = Session(Store(work / "store"))
        swept = session.sweep(
            build_case(task, work),
            axis="boundary_conditions.bias_V",
            values=list(BIASES_V),
            origin=0,
        )
        rows = {float(next(iter(r["assignments"].values()))): r for r in swept.rows}
        kept: dict[str, np.ndarray] = {}
        for bias_V in (0.0, 0.05):
            if rows[bias_V]["status"] != "ok":
                raise SystemExit(rows[bias_V]["error"])
            opened = session.open(rows[bias_V]["directory"])
            solution = solution_of(opened)
            mesh = solution.space.mesh
            scales = transport_model(solution).scales
            sys.stderr.write(f"{scales}\n{opened.quantities}\n")
            r, z = grid((0.0, 7.0, 560), (-9.0, 9.0, 1440))
            tag = f"{1e3 * bias_V:.0f}mV"
            kept |= {
                "r": r,
                "z": z,
                f"potential_mV {tag}": 1e3
                * scales.potential_V
                * on_grid(mesh, solution.potential, r, z),
                f"velocity {tag}": on_grid(mesh, solution.velocity, r, z),
                f"velocity_scale_m_s {tag}": np.array(scales.velocity_m_s),
                f"current_nA {tag}": np.array(1e9 * opened.quantities["current_A"]),
                f"flow_nm3_ns {tag}": np.array(1e18 * opened.quantities["eof_m3_s"]),
            }
            for ion in ("Na+", "Cl-"):
                share = ngs.CF(solution.concentration(ion))
                kept[f"{ion} over bulk {tag}"] = on_grid(mesh, share, r, z)
        kept |= mesh_arrays(mesh)
    np.savez_compressed(CACHE / f"base-pore-{salt_M:g}M.npz", **kept)


if __name__ == "__main__":
    main(float(sys.argv[1]))
