"""VER-44, VER-60: a 3D scene draws the field or coefficient it names, in SI, where it lives."""

from __future__ import annotations

import numpy as np
import pytest
from test_field_read import EXACT, Run, _polynomial, _run

from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.post.deployed import DeployedCoefficient
from nanopnp.post.scenes import coefficient_scene, drawable_fields, field_scene

SCALARS = ("phi_V", "c_Na+_mol_m3", "c_Cl-_mol_m3", "p_Pa")


@pytest.fixture(scope="module", params=["primitive", "logarithmic"])
def run(request: pytest.FixtureRequest) -> Run:
    return _run() if request.param == "primitive" else _run(log_variables=True)


def _held(run: Run, key: str) -> tuple[np.ndarray, int]:
    for _, cells, values in (run.fields.whole, run.fields.fluid):
        if key in values:
            return np.asarray(values[key], dtype=np.float64), len(cells)
    raise AssertionError(f"{key} is in neither set of fields")


def _extremes(values: np.ndarray) -> tuple[float, float]:
    return float(values.min()), float(values.max())


def test_ver44_a_field_scene_samples_the_solved_field_s_extremes(run: Run) -> None:
    # A scene of ln c, of a field unscaled, or over the membrane, where a concentration reads zero,
    # samples other extremes than the field's own nodes.
    assert drawable_fields(run.solution.model) == (*SCALARS[:3], "u_m_s", SCALARS[3])
    for key in SCALARS:
        nodal, cells = _held(run, key)
        scene = field_scene(run.solution, key)
        size = float(np.abs(nodal).max())
        assert scene.name == key
        assert scene.sampled == pytest.approx(_extremes(nodal), abs=EXACT * size)
        assert scene.elements == cells
    # A vector's extremes are its components' and the renderer's padding 0.
    velocity, cells = _held(run, "u_m_s")
    scene = field_scene(run.solution, "u_m_s")
    low, high = _extremes(velocity)
    expected = (min(low, 0.0), max(high, 0.0))
    assert scene.sampled == pytest.approx(expected, abs=EXACT * float(np.abs(velocity).max()))
    assert scene.elements == cells
    assert field_scene(run.solution).name == "phi_V"


def test_ver60_a_coefficient_scene_samples_the_coefficient_at_the_mesh_nodes() -> None:
    # A scene drawn at another order or on part of the mesh samples other extremes.
    import ngsolve as ngs

    run = _run()
    mesh = run.solution.space.mesh
    polynomial = _polynomial(2, 0)
    deployed = DeployedCoefficient(
        mesh=mesh,
        coefficient=polynomial(ngs.x, ngs.y),
        measures=AXISYMMETRIC,
        name="rho_fixed_C_m3",
        units="C/m^3",
    )
    scene = coefficient_scene(deployed)
    points_nm = np.asarray(run.fields.whole[0], dtype=np.float64) * 1e9
    nodal = np.asarray(polynomial(points_nm[:, 0], points_nm[:, 1]), dtype=np.float64)
    size = float(np.abs(nodal).max())
    assert scene.sampled == pytest.approx(_extremes(nodal), abs=EXACT * size)
    assert scene.elements == len(run.fields.whole[1]) == int(mesh.ne)
    assert scene.name == "rho_fixed_C_m3"
