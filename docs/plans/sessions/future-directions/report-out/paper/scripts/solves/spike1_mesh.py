"""Deform the base pore's mesh by Spike 1's constriction, for 1-a. No solve of the model runs.

Run from a worktree at 3dbeea8 after ``uv sync --frozen --all-extras``.
"""

from __future__ import annotations

import sys

import numpy as np
from fields import CACHE, SPIKES, Tally, begin, mesh_arrays

AMPLITUDE_NM = -0.6


def main() -> None:
    """Keep the mesh before and after the wall is drawn in at the centre of the lumen."""
    worktree = begin("3dbeea8")
    sys.path.insert(0, str(worktree / SPIKES / "spike-1-adjoint"))
    import kit
    import shape

    with Tally("1-a, the deformed mesh"):
        problem = kit.problem("0.1M+100mV")
        shape.extend(problem)
        kept = mesh_arrays(problem.mesh)
        problem.set_shape([0.0, 0.0, AMPLITUDE_NM, 0.0, 0.0])
        problem.quality()
        moved = problem.moved_data()
        # The adapter keeps the vertices' order, which the undeformed arrays confirm.
        assert np.allclose(problem.data.vertices, kept["points"])
        kept |= {"moved": moved.vertices, "amplitude_nm": np.array(AMPLITUDE_NM)}
    np.savez_compressed(CACHE / "spike1-mesh.npz", **kept)


if __name__ == "__main__":
    main()
