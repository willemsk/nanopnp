"""Solve Spike 3's pore with and without the sphere at the ratio 0.3 and +50 mV, for 3-a and 3-b.

Run from a worktree at 87110b6 after ``uv sync --frozen --all-extras``. The sphere stands at the
centre of the lumen and carries -4 e.
"""

from __future__ import annotations

import sys

import numpy as np
from fields import CACHE, SPIKES, Tally, begin, grid, mesh_arrays, on_grid

RATIO, POSITION_NM, BIAS_V, CHARGE_E = 0.3, 0.0, 0.05, -4.0


def main() -> None:
    """Keep both meshes, both solutions on a grid, and the numbers that the record holds."""
    worktree = begin("87110b6")
    sys.path.insert(0, str(worktree / SPIKES / "spike-3-open-pore-route"))
    import blocked_pore as spike

    kept: dict[str, np.ndarray] = {}
    r, z = grid((0.0, 8.0, 480), (-11.0, 11.0, 1320))
    radius_nm = RATIO * spike.PORE_RADIUS_NM
    body = spike.SphereBody(radius_nm, POSITION_NM)
    for tag, given, condition in (
        ("open", None, spike.Condition(BIAS_V, 0.0)),
        ("blocked", body, spike.Condition(BIAS_V, CHARGE_E)),
    ):
        with Tally(f"3-b, the {tag} pore"):
            mesh = spike.sphere_mesh(spike.BASE_MESH, body=given)
            solved = spike.solve(mesh, condition)
            found = spike.quantities(solved, BIAS_V)
            scales = solved.solution.model.scales
            sys.stderr.write(f"{found}\n")
            if given is not None:
                force = spike.analyte_forces(solved, spike.SHELLS_NM[RATIO])
                sys.stderr.write(f"{force}\n")
            kept |= {f"{key} {tag}": value for key, value in mesh_arrays(mesh).items()}
            kept[f"velocity_m_s {tag}"] = scales.velocity_m_s * on_grid(
                mesh, solved.solution.velocity, r, z
            )
            kept[f"potential_mV {tag}"] = (
                1e3 * scales.potential_V * on_grid(mesh, solved.solution.potential, r, z)
            )
    kept |= {"r": r, "z": z, "radius_nm": np.array(radius_nm)}
    np.savez_compressed(CACHE / "spike3-pore.npz", **kept)


if __name__ == "__main__":
    main()
