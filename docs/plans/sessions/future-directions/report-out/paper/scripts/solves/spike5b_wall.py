"""Follow Cl- at the wall of Spike 5b's long pore on its coarsest and finest mesh, for 5b-a.

Run from a worktree at 08427d0 with the extensions of Spikes 5b and 5a beside the project, as the
head of ``report-out/scripts/showcase/a5b1.py`` says. The model is the coupled-flux one without
stabilisation, at 0.5 M and zero bias. With 1.0 nm at the wall its path stops at -0.08 C/m2, and
the profile kept there is the iterate that the positivity check refused.
"""

from __future__ import annotations

import sys
from typing import Any

import numpy as np
from fields import CACHE, SPIKES, Tally, begin, mesh_arrays

CHARGES_C_M2 = (0.0, -0.02, -0.04, -0.06, -0.08)
ANION = "Cl-"


def main() -> None:
    """Walk both paths and keep the profiles along r."""
    worktree = begin("08427d0")
    sys.path.insert(0, str(worktree / SPIKES / "spike-5b-coupled-flux" / "scripts"))
    import lab

    from nanopnp.numerics.gates import GateViolationError, PositivityGate

    own = CACHE / "solves-5b"
    lab.RESULTS = own / "results"
    r = np.linspace(1.0e-4, 2.0 - 3.0e-5, 1200)
    refused: list[tuple[float, np.ndarray, Any, Any]] = []
    check = PositivityGate.check

    def checked(gate: Any) -> None:  # noqa: ANN401
        try:
            check(gate)
        except GateViolationError:
            value = gate.concentrations[ANION]
            least, where = gate.sampler.minimum(value)
            refused.append((least, np.asarray(where), gate.sampler.mesh, value))
            if len(refused) == 1:
                line = gate.sampler.mesh(r, np.full(r.size, float(where[1])))
                kept["profile coarse"] = np.asarray(value(line)).ravel()
                kept["z_nm"], kept["least"] = np.array(float(where[1])), np.array(least)
                kept.update({f"{k} coarse": v for k, v in mesh_arrays(gate.sampler.mesh).items()})
            raise

    PositivityGate.check = checked
    kept: dict[str, np.ndarray] = {"r": r}
    for tag, size in (("coarse", 1.0), ("fine", 0.2)):
        setup = lab.Setup("p", 0.5, f"wall-{size:g}", "S", "none", -0.12)
        walk = lab.Walk(setup, lab.store_of(setup, own), measure=False)
        with Tally(f"5b-a, {size:g} nm at the wall"):
            reached = None
            for charge in CHARGES_C_M2:
                point = walk.solve(reached, bias_V=0.0, wall_charge_C_m2=charge)
                sys.stderr.write(f"{tag} {charge}: {point.status}\n")
                if point.status != "ok":
                    break
                reached = point
            if tag == "fine":
                assert reached is not None
                solution = lab.solution_of(reached.result)
                mesh = solution.space.mesh
                scale = lab.transport_model(solution).scales.concentration_mol_m3
                line = mesh(r, np.full(r.size, float(kept["z_nm"])))
                value = scale * solution.concentration(ANION)
                kept["profile fine"] = np.asarray(value(line)).ravel()
                kept.update({f"{k} fine": v for k, v in mesh_arrays(mesh).items()})
    sys.stderr.write(f"least {kept['least']} at z = {kept['z_nm']}\n")
    np.savez_compressed(CACHE / "spike5b-wall.npz", **kept)


if __name__ == "__main__":
    main()
