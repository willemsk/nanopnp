"""VER-154 (FR-61, NUM-27) — the averages over the pore's inside against closed forms."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

import numpy as np
import pytest

from nanopnp.core.constants import AVOGADRO
from nanopnp.core.errors import InvalidValueError
from nanopnp.core.typing import Mesh, Numeric
from nanopnp.geometry.pore import CylinderPore
from nanopnp.geometry.shapes import outline_region
from nanopnp.mesh.adapter import MeshData, from_ngsolve
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS, mesh_cylinder_pore, size_wall
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.post.pore import (
    WALL_LAYER_NM,
    NoPoreError,
    PoreQuadrature,
    PotentialProfile,
    peaks,
    pore_averages,
    pore_quadrature,
    radial_potential,
    water_conductance,
)

EXACT = 1e-10
LAYER = 1e-2

CYLINDER = CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0)
CONE_NM = ((2.0, -3.0), (3.0, 3.0))
# The lumen of the pore whose wall also has an outer face in the reservoir, and that face's radius.
BODY_NM = ((2.0, -2.0), (2.6, 5.0))
OUTER_NM = 4.0

# a + b z + c r^2, dimensionless, z and r in nm.
FIELDS = {
    "potential": (0.4, -0.3, 0.07),
    "Na+": (2.0, 0.05, 0.02),
    "Cl-": (1.5, -0.04, 0.09),
}


@dataclass(frozen=True)
class Subject:
    """A mesh, its lumen's wall as (r, z) in nm, its fields and its quadrature."""

    wall_nm: tuple[tuple[float, float], tuple[float, float]]
    data: MeshData
    solution: ModelSolution
    quadrature: PoreQuadrature

    def radius(self, z: np.ndarray) -> np.ndarray:
        (r0, z0), (r1, z1) = self.wall_nm
        return np.asarray(r0 + (z - z0) * (r1 - r0) / (z1 - z0))

    def over_height(self, integrand: Callable[[np.ndarray], np.ndarray]) -> float:
        # Eight Gauss points: exact for a polynomial in z of degree up to 15.
        nodes, weights = np.polynomial.legendre.leggauss(8)
        z0, z1 = self.wall_nm[0][1], self.wall_nm[1][1]
        half = 0.5 * (z1 - z0)
        return float(half * weights @ integrand(0.5 * (z0 + z1) + half * nodes))

    def volume(self) -> float:
        return self.over_height(lambda z: np.pi * self.radius(z) ** 2)

    def integral(self, name: str) -> float:
        a, b, c = FIELDS[name]
        return self.over_height(
            lambda z: np.pi * self.radius(z) ** 2 * (a + b * z + 0.5 * c * self.radius(z) ** 2)
        )


def _field(name: str) -> Callable[[Numeric, Numeric], Numeric]:
    a, b, c = FIELDS[name]
    return lambda r, z: a + b * z + c * r * r


def _solution(mesh: Mesh) -> ModelSolution:
    import ngsolve as ngs

    solids = {name: 3.2 for name in mesh.GetMaterials() if name in ("membrane", "protein")}
    model = create("epnp-ns", solid_permittivities=solids)
    state = model.cold_state(mesh)
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    for field, component in zip(model.fields, state.components, strict=True):
        name = field.name.removeprefix("c_")
        if name in FIELDS:
            region = {} if field.domain is None else {"definedon": fluid}
            component.Set(_field(name)(ngs.x, ngs.y), **region)
    return ModelSolution(model=model, space=model.space(mesh), state=state)


def _body_mesh(wall_nm: tuple[tuple[float, float], ...] = BODY_NM) -> Mesh:
    # A tapered lumen through a body that stands out of the membrane into the cis reservoir. No
    # seam lies in the fluid at the body's two ends, so those heights cut triangles.
    import netgen.occ as occ
    import ngsolve as ngs

    z0, z1 = wall_nm[0][1], wall_nm[-1][1]

    def face(points: list[tuple[float, float]], name: str) -> occ.Shape:
        path = occ.WorkPlane().MoveTo(*points[0])
        for point in points[1:]:
            path = path.LineTo(*point)
        found = path.Close().Face()
        found.name = name
        return found

    body = face([wall_nm[0], (OUTER_NM, z0), (OUTER_NM, z1), *reversed(wall_nm[1:])], "protein")
    membrane = face([(OUTER_NM, -1.0), (10.0, -1.0), (10.0, 1.0), (OUTER_NM, 1.0)], "membrane")
    box = face([(0.0, -9.0), (10.0, -9.0), (10.0, 11.0), (0.0, 11.0)], "electrolyte")
    fluid = box - body - membrane
    for part in fluid.faces:
        part.name = "electrolyte"
    shape = occ.Glue([fluid, body, membrane])
    for edge in shape.edges:
        r, z = edge.center.x, edge.center.y
        if r < 1e-9:
            edge.name = "axis"
        elif abs(z) < 1.0 + 1e-9 and r > OUTER_NM - 1e-9:
            edge.name = "membrane"
        elif r < OUTER_NM + 1e-9 and z0 - 1e-9 < z < z1 + 1e-9:
            edge.name = "wall"
        else:
            edge.name = "cis" if z > 0.0 else "trans"
    size_wall(shape, 0.3)
    return ngs.Mesh(occ.OCCGeometry(shape, dim=2).GenerateMesh(maxh=2.0, grading=0.3))


def _mesh(name: str) -> Mesh:
    import netgen.occ as occ
    import ngsolve as ngs

    if name == "cylinder":
        return mesh_cylinder_pore(CYLINDER, maxh_nm=2.0, wall_h_nm=0.3)
    if name == "body":
        return _body_mesh()
    shape = outline_region(CONE_NM, 6.0, 10.0)
    size_wall(shape, 0.3)
    return ngs.Mesh(occ.OCCGeometry(shape, dim=2).GenerateMesh(maxh=2.0, grading=0.3))


WALLS = {"cylinder": ((2.0, -3.0), (2.0, 3.0)), "cone": CONE_NM, "body": BODY_NM}


@pytest.fixture(scope="module", params=list(WALLS))
def subject(request: pytest.FixtureRequest) -> Subject:
    mesh = _mesh(request.param)
    data = from_ngsolve(mesh)
    return Subject(WALLS[request.param], data, _solution(mesh), pore_quadrature(data))


@pytest.fixture(scope="module")
def cylinder() -> Subject:
    mesh = _mesh("cylinder")
    data = from_ngsolve(mesh)
    return Subject(WALLS["cylinder"], data, _solution(mesh), pore_quadrature(data))


def _to_e(solution: ModelSolution) -> float:
    return float(solution.model.scales.concentration_mol_m3 * AVOGADRO * 1e-27)


def _layer_charge(subject: Subject) -> tuple[float, float]:
    # The volume and the charge of the cylinder's shell beside its wall, in closed form.
    outer, length = 2.0, 6.0
    inner = outer - WALL_LAYER_NM
    a, b, c = (p - q for p, q in zip(FIELDS["Na+"], FIELDS["Cl-"], strict=True))
    assert b != 0.0, "the odd part of the field must cancel over the height, not be absent"
    area = np.pi * (outer**2 - inner**2)
    charge = length * (a * area + 0.5 * c * np.pi * (outer**4 - inner**4))
    return area * length, charge * _to_e(subject.solution)


def test_ver154_the_pores_volume_leaves_out_the_reservoirs_and_the_fluid_beside_its_body(
    subject: Subject,
) -> None:
    # Whole triangles at a mouth, or the fluid outside the body, would add up to a tenth or more.
    exact = subject.volume()
    assert abs(subject.quadrature.volume_nm3 - exact) < EXACT * exact


def test_ver154_no_point_lies_beyond_the_wall_or_the_mouths(subject: Subject) -> None:
    quadrature = subject.quadrature
    assert np.all(quadrature.r_nm < subject.radius(quadrature.z_nm))
    assert np.all(
        (quadrature.z_nm > subject.wall_nm[0][1]) & (quadrature.z_nm < subject.wall_nm[1][1])
    )


def test_ver154_the_fluid_behind_a_lip_of_the_wall_is_left_out_at_the_lips_height() -> None:
    # The wall's innermost crossing steps from the lip to the wall behind it. A triangle of the
    # pocket that spans the step, taken whole, puts fluid behind the lip in the pore, or drops
    # fluid above it.
    lip_nm = ((2.0, -3.0), (2.0, 0.0), (3.0, -1.5), (3.0, 3.0))
    found = pore_quadrature(from_ngsolve(_body_mesh(lip_nm)))
    exact = np.pi * (2.0**2 * 3.0 + 3.0**2 * 3.0)
    assert abs(found.volume_nm3 - exact) < EXACT * exact
    assert np.all(found.r_nm < np.where(found.z_nm < 0.0, 2.0, 3.0))


def test_ver154_each_ions_mean_carries_the_volumes_jacobian(subject: Subject) -> None:
    # Without r the mean of c r^2 is off by a third, and the source work's averages omit it.
    found = pore_averages(subject.solution, subject.quadrature).concentrations_M
    scale = subject.solution.model.scales.concentration_M
    assert set(found) == {"Na+", "Cl-"}
    for name, mean in found.items():
        exact = subject.integral(name) / subject.volume() * scale
        assert abs(mean - exact) < EXACT * abs(exact), name


def test_ver154_the_mobile_charge_is_the_ions_and_its_parts_add_up(subject: Subject) -> None:
    found = pore_averages(subject.solution, subject.quadrature)
    exact = (subject.integral("Na+") - subject.integral("Cl-")) * _to_e(subject.solution)
    assert abs(found.charge_e - exact) < EXACT * abs(exact)
    parts = found.wall_charge_e + found.bulk_charge_e
    assert abs(parts - found.charge_e) < EXACT * abs(exact)


def test_ver154_the_wall_layer_is_the_shell_beside_the_wall_whatever_distance_the_model_reads(
    cylinder: Subject,
) -> None:
    # The solution's own distance is the constant that stands for no wall correction: read in
    # place of the exact one, it leaves the layer empty in silence.
    assert isinstance(cylinder.solution.wall_distance_nm, float)
    assert cylinder.solution.wall_distance_nm > WALL_LAYER_NM
    volume, charge = _layer_charge(cylinder)
    found = pore_averages(cylinder.solution, cylinder.quadrature)
    assert abs(cylinder.quadrature.layer_nm3 - volume) < LAYER * volume
    assert abs(found.wall_charge_e - charge) < LAYER * abs(charge)


@pytest.mark.parametrize("margin_nm", [0.0, 0.1])
def test_ver154_the_averaged_potential_weighs_each_ring_by_its_radius(
    subject: Subject, margin_nm: float
) -> None:
    found = radial_potential(subject.solution, subject.data, margin_nm=margin_nm)
    z0, z1 = subject.wall_nm[0][1], subject.wall_nm[1][1]
    assert found.z_nm.shape == (201,)
    assert found.z_nm[0] - z0 == pytest.approx((z1 - z0) / 402)
    a, b, c = FIELDS["potential"]
    reach = subject.radius(found.z_nm) - margin_nm
    exact = (a + b * found.z_nm + 0.5 * c * reach**2) * subject.solution.model.scales.potential_V
    assert np.max(np.abs(found.potential_V - exact)) < EXACT * np.max(np.abs(exact))


def test_ver154_a_margin_wider_than_the_pore_is_refused(cylinder: Subject) -> None:
    with pytest.raises(InvalidValueError, match="smallest radius, 2 nm"):
        radial_potential(cylinder.solution, cylinder.data, margin_nm=2.0)


def test_ver154_the_extrema_are_found_at_their_heights_with_their_signs() -> None:
    z = np.linspace(-3.0, 3.0, 201)
    well, hill = z[60], z[150]
    values = 0.02 * np.exp(-(((z - hill) / 0.4) ** 2)) - 0.05 * np.exp(-(((z - well) / 0.4) ** 2))
    # A ripple of a thousandth of the range is no peak.
    values = values + 3.5e-5 * np.cos(40.0 * z)
    found = peaks(PotentialProfile(z, values))
    step = z[1] - z[0]
    assert [peak.potential_V > 0.0 for peak in found] == [False, True]
    assert abs(found[0].z_nm - well) <= step and abs(found[1].z_nm - hill) <= step
    assert found[0].potential_V == pytest.approx(-0.05, abs=1e-4)
    assert found[1].prominence_V == pytest.approx(0.02, abs=2e-4)


def test_ver154_a_monotonic_profile_and_round_off_have_no_extremum() -> None:
    z = np.linspace(-3.0, 3.0, 201)
    assert peaks(PotentialProfile(z, 0.01 * z)) == ()
    # Nor has the round-off of an uncharged pore at zero bias.
    assert peaks(PotentialProfile(z, 1e-17 * np.cos(9.0 * z))) == ()


def test_ver154_the_water_flow_over_the_bias_keeps_its_sign_and_has_none_at_zero() -> None:
    assert water_conductance(-3.0e-18, 0.15) == pytest.approx(-2.0e-17, rel=1e-15)
    assert water_conductance(3.0e-18, -0.15) == pytest.approx(-2.0e-17, rel=1e-15)
    assert water_conductance(1.0e-27, 0.0) is None


def test_ver154_a_mesh_that_names_no_wall_is_refused(cylinder: Subject) -> None:
    unnamed = cylinder.data.renamed(boundaries={"wall": "surface"})
    with pytest.raises(NoPoreError, match="names no boundary 'wall'"):
        pore_quadrature(unnamed)
    with pytest.raises(NoPoreError, match="names no boundary 'wall'"):
        radial_potential(cylinder.solution, unnamed)


def test_ver154_a_wall_with_a_gap_is_refused_and_not_averaged_past(cylinder: Subject) -> None:
    # The fluid beside a gap would drop out of the volume in silence.
    data = cylinder.data
    wall = data.boundaries.index("wall")
    height = data.vertices[data.edges][:, :, 1].mean(axis=1)
    keep = ~((data.edge_group == wall) & (np.abs(height) < 1.0))
    gapped = replace(data, edges=data.edges[keep], edge_group=data.edge_group[keep])
    with pytest.raises(NoPoreError, match="does not cross"):
        pore_quadrature(gapped)
    with pytest.raises(NoPoreError, match="does not cross"):
        radial_potential(cylinder.solution, gapped)
