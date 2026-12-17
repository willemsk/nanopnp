"""VER-01, VER-02, VER-58, QR-12 at Tier 1: the deposit, its transfer and the gates it fails."""

from __future__ import annotations

import logging
import math
from dataclasses import replace

import ngsolve as ngs
import numpy as np
import pytest
from netgen.geom2d import SplineGeometry

from nanopnp.charge.deposit import (
    SOLID_SHARE_MIN,
    UNCOVERED_TOL,
    Deposit,
    DepositedCharge,
    basis_exponents,
    check_solid_share,
    deposit,
    geometry_digest,
    gridfunction,
    lattice_masses,
    locate,
    triangle_rule,
)
from nanopnp.charge.fields import (
    CONSERVATION_TOL,
    QUADRATURE_TOL,
    RING_TOL,
    ChargeFieldError,
    DepositConservation,
    check_deposit_conservation,
    deposit_conservation,
)
from nanopnp.charge.kernel import SourceAtoms, sum_kernel
from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.errors import refusal_of
from nanopnp.density.grid import RadialGrid, RingMaximum
from nanopnp.gui.web.checks import said
from nanopnp.gui.workbench.interface import Look
from nanopnp.mesh.adapter import MeshData, from_ngsolve, to_ngsolve
from nanopnp.numerics.measures import AXISYMMETRIC

logger = logging.getLogger(__name__)

H = 0.005


def _mesh(*, maxh: float = 0.12, r_max: float = 5.0, protein: bool = True) -> MeshData:
    geometry = SplineGeometry()
    geometry.AddRectangle((0.0, -2.5), (r_max, 2.5), bcs=["trans", "wall", "cis", "axis"])
    geometry.SetMaterial(1, "water")
    if protein:
        geometry.AddRectangle(
            (0.5, -1.5), (min(4.5, r_max - 0.2), 1.5), leftdomain=2, rightdomain=1, bc="interface"
        )
        geometry.SetMaterial(2, "protein")
    return from_ngsolve(ngs.Mesh(geometry.GenerateMesh(maxh=maxh)))


def _atoms(
    r_nm: list[float],
    z_nm: list[float],
    width_nm: list[float],
    charge_e: list[float],
    *,
    shift_z_nm: float = 0.0,
) -> SourceAtoms:
    count = len(r_nm)
    return SourceAtoms(
        r_nm=np.asarray(r_nm, dtype=np.float64),
        z_nm=np.asarray(z_nm, dtype=np.float64) - shift_z_nm,
        width_nm=np.asarray(width_nm, dtype=np.float64),
        weight_e=np.asarray(charge_e, dtype=np.float64),
        frame=np.zeros(count, dtype=np.int64),
        atom=np.arange(count, dtype=np.int64),
        frames=1,
        shift_z_nm=shift_z_nm,
    )


@pytest.fixture(scope="module")
def mesh_data() -> MeshData:
    return _mesh()


@pytest.fixture(scope="module")
def several() -> SourceAtoms:
    return _atoms(
        [0.0, 0.6, 1.5, 2.2, 3.9],
        [0.1, -0.4, 0.3, 1.1, -1.2],
        [0.05, 0.1, 0.0112, 0.085, 0.11],
        [1.0, -2.0, 0.5, -1.0, 0.25],
    )


def _report(
    atoms: SourceAtoms, grid: RadialGrid, found: Deposit, data: MeshData
) -> DepositConservation:
    mesh = to_ngsolve(data)
    field = gridfunction(found, mesh)
    measures = replace(AXISYMMETRIC, element_order=max(found.order, 1))
    return deposit_conservation(atoms, grid, field, mesh, measures)


@pytest.mark.parametrize("degree", [0, 1, 3, 5, 7])
def test_ver58_triangle_rule_is_exact_to_its_degree(degree: int) -> None:
    barycentric, weights = triangle_rule(degree)
    xi, eta = barycentric[:, 1], barycentric[:, 2]
    for a in range(degree + 1):
        for b in range(degree + 1 - a):
            exact = math.factorial(a) * math.factorial(b) / math.factorial(a + b + 2)
            assert 0.5 * float(weights @ (xi**a * eta**b)) == pytest.approx(exact, rel=1e-13)


def test_ver58_locate_counts_every_node_once_and_lowest_index_wins(mesh_data: MeshData) -> None:
    grid = RadialGrid.from_axes(
        np.arange(0, 1001) * H, np.arange(-500, 501) * H, np.ones((1001, 1001))
    )
    nodes, _ = lattice_masses(grid)
    owner = locate(mesh_data, nodes, cell_nm=H)
    assert np.all(owner >= 0)
    # Brute force on a sample: the lowest index among the elements containing each node.
    corners = mesh_data.vertices[mesh_data.triangles]
    rng = np.random.default_rng(1)
    for node in rng.choice(nodes.shape[0], 200, replace=False):
        p = nodes[node]
        a, b, c = corners[:, 0], corners[:, 1], corners[:, 2]

        def cross(u: np.ndarray, v: np.ndarray, p: np.ndarray = p) -> np.ndarray:
            return (v[:, 0] - u[:, 0]) * (p[1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (p[0] - u[:, 0])

        signs = np.stack([cross(a, b), cross(b, c), cross(c, a)], axis=1)
        inside = np.flatnonzero(np.all(signs >= -1e-12, axis=1))
        assert owner[node] == inside.min()


@pytest.mark.parametrize("order", [1, 2, 3])
def test_ver58_deposit_moments_equal_the_lattice_against_every_monomial(
    mesh_data: MeshData, several: SourceAtoms, order: int
) -> None:
    grid = sum_kernel(several, H).grid
    found = deposit(grid, mesh_data, order)
    mesh = to_ngsolve(mesh_data)
    field = gridfunction(found, mesh)
    nodes, masses = lattice_masses(grid)
    scale = float(np.sum(np.abs(masses)))
    for a, b in basis_exponents(order):
        lattice = float(np.sum(masses * nodes[:, 0] ** a * nodes[:, 1] ** b))
        integrated = ngs.Integrate(field * ngs.x ** (a + 1) * ngs.y**b, mesh, order=2 * order + 4)
        assert abs(integrated - lattice) <= 1e-12 * scale * 5.0 ** (a + b), (a, b)
    per_element = ngs.Integrate(field * ngs.x, mesh, order=order + 3, element_wise=True)
    charges = 2.0 * math.pi * 1e-27 * per_element.NumPy()
    assert np.max(np.abs(charges - found.element_charge_C)) <= 1e-12 * scale * 2 * math.pi * 1e-27


def test_ver58_p0_misses_the_first_moment_that_p1_keeps(
    mesh_data: MeshData, several: SourceAtoms
) -> None:
    grid = sum_kernel(several, H).grid
    mesh = to_ngsolve(mesh_data)
    lattice = grid.integral(z_weight=grid.z_nm)
    errors = {}
    for order in (0, 1):
        found = deposit(grid, mesh_data, order)
        field = gridfunction(found, mesh)
        moment = 2.0 * math.pi * 1e-27 * ngs.Integrate(field * ngs.x * ngs.y, mesh, order=6)
        errors[order] = abs(moment - lattice) / abs(grid.planar_integral())
        assert found.charge_C() == pytest.approx(grid.planar_integral(), rel=1e-12)
    logger.info("first z-moment error relative to Q: P0 %.3e, P1 %.3e", errors[0], errors[1])
    assert errors[1] < 1e-12
    assert errors[0] > 1e-4


def test_ver58_ngsolve_field_equals_the_payload(
    mesh_data: MeshData, several: SourceAtoms, tmp_path
) -> None:
    grid = sum_kernel(several, H).grid
    found = Deposit.read(deposit(grid, mesh_data, 2).write(tmp_path / "deposit.npz"))
    mesh = to_ngsolve(mesh_data)
    field = gridfunction(found, mesh)
    assert field.space.globalorder == found.order == 2
    rng = np.random.default_rng(3)
    elements = rng.choice(mesh_data.element_count, 300, replace=False)
    corners = mesh_data.vertices[mesh_data.triangles[elements]]
    weights = rng.dirichlet(np.ones(3), size=elements.size)
    points = np.einsum("mv,mvd->md", weights, corners)
    located = mesh(points[:, 0], points[:, 1])
    assert np.array_equal(located["nr"], elements)
    ngsolve_values = field(located).reshape(-1)
    payload = found.evaluate(points, elements)
    assert np.max(np.abs(ngsolve_values - payload)) <= 1e-10 * np.max(np.abs(payload))
    charge = DepositedCharge(deposit=found, field=field)
    assert charge.volume_density_C_m3() is field
    assert not charge.is_areal


def test_ver01_dropped_renormalisation_fails_the_producer_leg_only(mesh_data: MeshData) -> None:
    atoms = _atoms([0.0], [0.0], [0.05], [1.0])
    grid = sum_kernel(atoms, H, renormalise=False).grid
    report = _report(atoms, grid, deposit(grid, mesh_data, 2), mesh_data)
    logger.info(
        "unrenormalised: producer %.3e, consumer %.3e", report.producer_error, report.consumer_error
    )
    assert report.producer_error == pytest.approx(-(H**2) / (6 * 0.05**2), rel=0.1)
    assert abs(report.consumer_error) <= 1e-12
    with pytest.raises(ChargeFieldError, match="producer leg"):
        check_deposit_conservation(report)


def test_ver01_truncated_patch_fails_the_producer_leg(mesh_data: MeshData) -> None:
    atoms = _atoms([2.0], [0.0], [0.1], [1.0])
    grid = sum_kernel(atoms, H, half_widths=2.0, renormalise=False).grid
    report = _report(atoms, grid, deposit(grid, mesh_data, 2), mesh_data)
    continuous = 1 - math.erf(2.0) ** 2
    returned = 2 * H * math.exp(-4.0) / (0.1 * math.sqrt(math.pi))
    assert report.producer_error == pytest.approx(-(continuous - returned), rel=0.01)
    with pytest.raises(ChargeFieldError, match="producer leg"):
        check_deposit_conservation(report)


def test_ver01_unweighted_gram_fails_the_consumer_leg_only(mesh_data: MeshData) -> None:
    atoms = _atoms([0.05], [0.0], [0.08], [1.0])
    grid = sum_kernel(atoms, H).grid
    report = _report(atoms, grid, deposit(grid, mesh_data, 2, weighted=False), mesh_data)
    logger.info("unweighted Gram: consumer %.3e", report.consumer_error)
    assert abs(report.producer_error) <= 1e-12
    assert abs(report.consumer_error) > CONSERVATION_TOL
    with pytest.raises(ChargeFieldError, match="consumer leg"):
        check_deposit_conservation(report)


def test_ver02_dropped_jacobian_renormalised_globally_fails_the_planes_only(
    mesh_data: MeshData,
) -> None:
    atoms = _atoms([1.0, 4.0], [-1.0, 1.0], [0.1, 0.1], [1.0, 1.0])
    good = sum_kernel(atoms, H).grid
    radius = good.r_nm[None, :]
    values = np.divide(
        good.values, 2.0 * math.pi * radius, out=np.zeros_like(good.values), where=radius > 0
    )
    broken = RadialGrid(origin_nm=good.origin_nm, spacing_nm=good.spacing_nm, values=values)
    broken = replace(
        broken, values=broken.values * good.planar_integral() / broken.planar_integral()
    )
    report = _report(atoms, broken, deposit(broken, mesh_data, 2), mesh_data)
    assert abs(report.producer_error) <= 1e-12
    assert abs(report.consumer_error) <= 1e-12
    middle = report.planes_nm.index(min(report.planes_nm, key=abs))
    below = report.grid_cumulative_C[middle] / ELEMENTARY_CHARGE
    logger.info(
        "dropped Jacobian: %.4f e below z = %.3f nm where the atoms put %.4f e",
        below,
        report.planes_nm[middle],
        report.source_cumulative_C[middle] / ELEMENTARY_CHARGE,
    )
    assert below == pytest.approx(1.6, abs=0.02)
    assert report.source_cumulative_C[middle] / ELEMENTARY_CHARGE == pytest.approx(1.0, abs=5e-3)
    with pytest.raises(ChargeFieldError, match="export lattice disagrees with the source atoms"):
        check_deposit_conservation(report)
    check_deposit_conservation(_report(atoms, good, deposit(good, mesh_data, 2), mesh_data))


def test_ver01_ver02_correct_deposit_passes_every_gate(
    mesh_data: MeshData, several: SourceAtoms
) -> None:
    grid = sum_kernel(several, H).grid
    report = check_deposit_conservation(
        _report(several, grid, deposit(grid, mesh_data, 2), mesh_data)
    )
    summary = report.summary()
    logger.info("correct deposit: %s", summary)
    assert abs(report.producer_error) < 1e-12
    assert abs(report.consumer_error) < 1e-12
    assert report.worst_plane("grid")[1] < 1e-12
    assert report.worst_plane("mesh")[1] < CONSERVATION_TOL
    assert summary["per_plane"]["count"] == 12  # type: ignore[index]


def test_ver58_first_z_moment_is_the_source_moment_less_the_shift(mesh_data: MeshData) -> None:
    centre = 0.37
    z_source = [0.4, -0.2, 1.1]
    charges = [1.0, -2.0, 0.5]
    atoms = _atoms([1.0, 2.0, 3.0], z_source, [0.1, 0.085, 0.0112], charges, shift_z_nm=centre)
    grid = sum_kernel(atoms, H).grid
    found = deposit(grid, mesh_data, 2)
    mesh = to_ngsolve(mesh_data)
    field = gridfunction(found, mesh)
    moment = 2.0 * math.pi * 1e-27 * ngs.Integrate(field * ngs.x * ngs.y, mesh, order=6)
    expected = sum(q * (z - centre) for q, z in zip(charges, z_source, strict=True))
    assert moment / ELEMENTARY_CHARGE == pytest.approx(expected, abs=1e-9)
    unshifted = _atoms([1.0, 2.0, 3.0], z_source, [0.1, 0.085, 0.0112], charges)
    plain = sum_kernel(unshifted, H).grid.integral(z_weight=sum_kernel(unshifted, H).grid.z_nm)
    assert plain / ELEMENTARY_CHARGE != pytest.approx(expected, abs=1e-3)


def test_qr12_solid_share_gate_names_the_share_and_the_shift(mesh_data: MeshData) -> None:
    r, z = [1.0, 2.0, 3.0], [0.2, -0.5, 0.9]
    passed = check_solid_share(
        _atoms(r, z, [0.1] * 3, [1.0, -1.0, 2.0]), mesh_data, ("protein",), cell_nm=H
    )
    assert passed.share == pytest.approx(1.0)
    assert passed.by_material["protein"] == pytest.approx(4.0)
    shifted = _atoms(r, z, [0.1] * 3, [1.0, -1.0, 2.0], shift_z_nm=5.0)
    with pytest.raises(ChargeFieldError) as raised:
        check_solid_share(shifted, mesh_data, ("protein",), cell_nm=H)
    message = str(raised.value)
    assert f"{SOLID_SHARE_MIN:g}" in message
    assert "z - 5 nm" in message
    assert "0 of sum |q_i|" in message


def test_qr12_charge_on_no_element_is_refused_naming_its_location() -> None:
    small = _mesh(r_max=1.2, protein=False)
    atoms = _atoms([1.5], [0.3], [0.1], [1.0])
    grid = sum_kernel(atoms, H).grid
    with pytest.raises(ChargeFieldError) as raised:
        deposit(grid, small, 2)
    message = str(raised.value)
    assert "falls on no element" in message
    assert "(r, z) = (1.5, 0.3) nm" in message


def test_qr12_charge_on_no_element_below_the_tolerance_is_deposited() -> None:
    small = _mesh(r_max=1.2, protein=False)
    atoms = _atoms([0.3, 1.5], [0.0, 0.3], [0.1, 0.1], [1.0, 1.0e-14])
    grid = sum_kernel(atoms, H).grid
    found = deposit(grid, small, 2)
    ratio, where = found.uncovered
    assert where == pytest.approx((1.5, 0.3))
    assert 0.0 < ratio <= UNCOVERED_TOL


def test_qr12_deposit_on_a_permuted_mesh_is_refused_naming_both_digests(
    mesh_data: MeshData, several: SourceAtoms
) -> None:
    found = deposit(sum_kernel(several, H).grid, mesh_data, 2)
    permutation = np.random.default_rng(7).permutation(mesh_data.element_count)
    permuted = MeshData(
        vertices=mesh_data.vertices,
        triangles=mesh_data.triangles[permutation],
        triangle_material=mesh_data.triangle_material[permutation],
        materials=mesh_data.materials,
        edges=mesh_data.edges,
        edge_group=mesh_data.edge_group,
        boundaries=mesh_data.boundaries,
    )
    with pytest.raises(ChargeFieldError) as raised:
        gridfunction(found, to_ngsolve(permuted))
    message = str(raised.value)
    assert found.geometry_digest in message
    assert geometry_digest(permuted) in message


def _stopped(build: object) -> ChargeFieldError:
    with pytest.raises(ChargeFieldError) as raised:
        build()  # type: ignore[operator]
    return raised.value


def test_qr12_each_deposit_check_carries_its_numbers_and_the_workbench_words_it(
    mesh_data: MeshData, several: SourceAtoms
) -> None:
    grid = sum_kernel(several, H).grid
    good = _report(several, grid, deposit(grid, mesh_data, 2), mesh_data)
    reference = good.reference_C
    off = 2 * CONSERVATION_TOL * reference
    raised = [*good.mesh_cumulative_C]
    raised[3] += off
    reports = {
        "net charge": replace(good, q_net_C=0.0),
        "lattice extent": replace(
            good, ring=RingMaximum(10 * RING_TOL * good.interior_maximum, 4.0, 2.0)
        ),
        "quadrature": replace(
            good, q_mesh_refined_C=good.q_mesh_C + 10 * QUADRATURE_TOL * reference
        ),
        "producer leg": replace(good, q_grid_C=good.q_grid_C + off),
        "consumer leg": replace(
            good, q_mesh_C=good.q_mesh_C + off, q_mesh_refined_C=good.q_mesh_C + off
        ),
        "cumulative charge (lattice)": replace(
            good, grid_cumulative_C=tuple(value + off for value in good.grid_cumulative_C)
        ),
        "cumulative charge (mesh)": replace(good, mesh_cumulative_C=tuple(raised)),
    }
    stopped = {
        name: _stopped(lambda r=r: check_deposit_conservation(r)) for name, r in reports.items()
    }
    r, z = [1.0, 2.0, 3.0], [0.2, -0.5, 0.9]
    shifted = _atoms(r, z, [0.1] * 3, [1.0, -1.0, 2.0], shift_z_nm=5.0)
    stopped["solid share"] = _stopped(
        lambda: check_solid_share(shifted, mesh_data, ("protein",), cell_nm=H)
    )
    small = _mesh(r_max=1.2, protein=False)
    outside = sum_kernel(_atoms([1.5], [0.3], [0.1], [1.0]), H).grid
    stopped["mesh coverage"] = _stopped(lambda: deposit(outside, small, 2))
    numbers = {name: dict(error.numbers) for name, error in stopped.items()}
    worded = {name: said(refusal_of(error), Look().text) for name, error in stopped.items()}
    e = ELEMENTARY_CHARGE

    assert {name: error.criterion for name, error in stopped.items()} == {
        name: name for name in stopped
    }
    assert numbers["net charge"] == {"q_net_e": 0.0, "limit_e": 1e-6}
    assert numbers["lattice extent"] == {
        "ratio": reports["lattice extent"].ring_ratio,
        "tolerance": RING_TOL,
        "widths": 6.0,
        "r_nm": 4.0,
        "z_nm": 2.0,
    }
    assert numbers["quadrature"]["error"] == reports["quadrature"].quadrature_error
    assert numbers["producer leg"]["error"] == reports["producer leg"].producer_error
    assert numbers["producer leg"]["q_grid_e"] == reports["producer leg"].q_grid_C / e
    assert numbers["consumer leg"]["error"] == reports["consumer leg"].consumer_error
    assert numbers["consumer leg"]["q_mesh_e"] == reports["consumer leg"].q_mesh_C / e
    for side, name in (("grid", "lattice"), ("mesh", "mesh")):
        plane, error = reports[f"cumulative charge ({name})"].worst_plane(side)
        assert numbers[f"cumulative charge ({name})"]["error"] == error
        assert numbers[f"cumulative charge ({name})"]["z_nm"] == plane
    assert numbers["cumulative charge (mesh)"]["z_nm"] == good.planes_nm[3]
    assert numbers["solid share"] == {"share": 0.0, "minimum": SOLID_SHARE_MIN, "shift_nm": 5.0}
    assert numbers["mesh coverage"]["ratio"] == pytest.approx(1.0)
    assert (numbers["mesh coverage"]["r_nm"], numbers["mesh coverage"]["z_nm"]) == pytest.approx(
        (1.5, 0.3)
    )
    assert {name: each.title for name, each in worded.items() if each is not None} == {
        "net charge": "The structure carries no net charge",
        "lattice extent": "The charge map could not be made",
        "quadrature": "The charge map could not be made",
        "producer leg": "The charge map could not be made",
        "consumer leg": "The charge map could not be made",
        "cumulative charge (lattice)": "The charge map could not be made",
        "cumulative charge (mesh)": "The charge map could not be made",
        "solid share": "The structure's charge lies outside the pore's solid",
        "mesh coverage": "Charge falls outside the mesh",
    }
    assert all(each is not None and each.field is None for each in worded.values())
    mesh = worded["cumulative charge (mesh)"]
    assert mesh is not None
    assert "the mesh carries" in mesh.lines[0]
    assert "Report it" in mesh.lines[1]
