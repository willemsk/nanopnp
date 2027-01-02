"""NUM-17 and QR-12: the state gates abort a coupled solve that is driven into each violation."""

import math
from dataclasses import replace

import ngsolve as ngs
import pytest

from nanopnp.core.scaling import REFERENCE_DIFFUSIVITY_M2_S, debye_length_nm
from nanopnp.geometry.pore import CylinderPore
from nanopnp.materials.electrolyte import Electrolyte, IonSpecies
from nanopnp.mesh.primitives import (
    CoupledBoundaries,
    CylinderGeometry,
    SlabGeometry,
    mesh_cylinder_pore,
)
from nanopnp.numerics.gates import GateViolationError, maximum_packing_M
from nanopnp.numerics.measures import PLANAR, Measures
from nanopnp.physics.registry import create

AXISYMMETRIC = Measures(symmetry="axisymmetric", element_order=2)


CROWDED = CoupledBoundaries(
    potential="wall|end", concentration="end", velocity="wall", velocity_axis="axis"
)


def _crowded_cylinder(wall_h_nm: float) -> ngs.Mesh:
    return CylinderGeometry(radius_nm=2.0, length_nm=4.0).generate(maxh_nm=0.3, wall_h_nm=wall_h_nm)


# PHY-05, PHY-06, VER-08, VER-160 (c)
def test_num17_packing_gate_aborts_a_coupled_solve_at_high_salt() -> None:
    model = create("epnp-ns", concentration_M=7.0, fluid="electrolyte")
    mesh = _crowded_cylinder(debye_length_nm(7.0) / 5.0)

    with pytest.raises(GateViolationError) as raised:
        model.solve(
            mesh,
            AXISYMMETRIC,
            boundaries=CROWDED,
            potential_values=mesh.BoundaryCF({"wall": -1.0, "end": 0.0}),
            wall_distance_nm=2.0 - ngs.x,
        )

    violation = raised.value
    assert violation.gate == "packing fraction"
    # The start is the bulk everywhere, two ions of 7 M each.
    assert violation.value == pytest.approx(2.0 * 7.0 / maximum_packing_M(), rel=1e-6)
    assert violation.location is not None, "QR-12 requires the offending coordinate"
    radial, axial = violation.location
    assert 0.0 <= radial <= 2.0
    assert 0.0 <= axial <= 4.0
    assert "packing fraction" in str(violation)
    assert maximum_packing_M() == pytest.approx(13.3, abs=0.1)


# PHY-06, NUM-17
def test_ver160_point_ions_converge_past_the_limit_to_the_closed_form_at_the_wall() -> None:
    # A gate that stopped every model refuses a state the classical equations hold; one that
    # measured the wrong sample set would record a packing below the wall's.
    bulk_M = 5.0
    model = create("pnp-ns", concentration_M=bulk_M, fluid="electrolyte")
    mesh = _crowded_cylinder(debye_length_nm(bulk_M) / 10.0)
    solution = model.solve(
        mesh,
        AXISYMMETRIC,
        boundaries=CROWDED,
        potential_values=mesh.BoundaryCF({"wall": -1.0, "end": 0.0}),
    )
    assert solution.newton is not None
    assert solution.newton.converged

    value, (radial, axial) = model.packing(mesh, solution.state, AXISYMMETRIC).measure()
    expected = 2.0 * bulk_M / maximum_packing_M() * math.cosh(1.0)
    assert expected == pytest.approx(1.16, abs=0.005)
    assert value == pytest.approx(expected, rel=0.02)
    assert radial == pytest.approx(2.0, abs=1e-3), "the crowding is at the wall"
    assert 0.0 <= axial <= 4.0


# PHY-06, NUM-17
@pytest.mark.parametrize("name", ["epnp-ns", "pnp-ns"])
@pytest.mark.parametrize("broken", [math.nan, math.inf])
def test_ver160_a_packing_that_is_not_finite_is_refused_with_and_without_ion_size(
    name: str, broken: float
) -> None:
    model = create(name, concentration_M=0.1)
    mesh = mesh_cylinder_pore(CylinderPore(reservoir_radius_nm=20.0), maxh_nm=6.0)
    state = model.cold_state(mesh)
    model.packing(mesh, state, AXISYMMETRIC).check()

    state.components[1].vec[0] = broken
    with pytest.raises(GateViolationError, match="packing fraction"):
        model.packing(mesh, state, AXISYMMETRIC).check()


# NUM-02, VER-16
def test_num17_positivity_gate_aborts_an_under_resolved_pnp_solve() -> None:
    base = Electrolyte.from_parameter_file()
    electrolyte = replace(
        base,
        species=tuple(
            IonSpecies(
                name=ion.name,
                valence=ion.valence,
                diffusivity_0=REFERENCE_DIFFUSIVITY_M2_S,
                steric_diameter=ion.steric_diameter,
                temperature_K=ion.temperature_K,
            )
            for ion in base.species
        ),
    )
    model = create(
        "pnp", electrolyte=electrolyte, classical=True, concentration_M=1.0, fluid="electrolyte"
    )
    cation, anion = model.species
    boundaries = CoupledBoundaries(
        potential="wall|bulk", concentration={cation: "wall|bulk", anion: "bulk"}
    )
    screening_nm = debye_length_nm(1.0)
    mesh = SlabGeometry(width_nm=20.0, height_nm=0.5).generate(
        maxh_nm=0.5, wall_h_nm=screening_nm / 5.0
    )
    concentrations = {
        cation: mesh.BoundaryCF({"wall": 0.01, "bulk": 1.0}),
        anion: ngs.CF(1.0),
    }

    previous = None
    for bias in (1.0, 2.0, 4.0):
        previous = model.solve(
            mesh,
            PLANAR,
            boundaries=boundaries,
            potential_values=mesh.BoundaryCF({"wall": -bias, "bulk": 0.0}),
            concentration_values=concentrations,
            initial=previous,
        )

    with pytest.raises(GateViolationError) as raised:
        model.solve(
            mesh,
            PLANAR,
            boundaries=boundaries,
            potential_values=mesh.BoundaryCF({"wall": -8.0, "bulk": 0.0}),
            concentration_values=concentrations,
            initial=previous,
        )

    violation = raised.value
    assert violation.gate == "concentration positivity"
    assert violation.quantity == anion
    assert violation.value <= 0.0
    assert violation.location is not None


def test_num17_gates_sample_the_fluid_only() -> None:
    model = create("epnp-ns", concentration_M=0.1)
    mesh = mesh_cylinder_pore(CylinderPore(reservoir_radius_nm=20.0), maxh_nm=6.0)
    space = model.space(mesh)
    state = ngs.GridFunction(space)
    for index, _ in enumerate(model.species, start=1):
        state.components[index].Set(ngs.CF(1.0))

    state_gates, _ = model.gates(mesh, state, AXISYMMETRIC)
    for gate in state_gates:
        gate.check()

    sampled = state_gates[0].sampler.points
    assert len(sampled) > 0
    pore = CylinderPore()
    half, lumen = pore.half_thickness_nm, pore.pore_radius_nm
    inside_membrane = [(r, z) for r, z in sampled if abs(z) < half - 1e-9 and r > lumen + 1e-9]
    assert not inside_membrane, f"the gate sampled the membrane at {inside_membrane[:3]}"
