"""The NUM-28 axial force on an analyte: w, the tensors and the route record (VER-22)."""

import math
from pathlib import Path

import numpy as np
import pytest

from nanopnp.core.errors import ComputedValueError, InvalidValueError
from nanopnp.core.scaling import Scales
from nanopnp.geometry.analyte import AnalyteInBoxGeometry, PoreWithAnalyte, SphereBody
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.vocabulary import POTENTIAL, PRESSURE, VELOCITY
from nanopnp.mesh.adapter import MeshData
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS, mesh_cylinder_pore, mesh_pore_with_analyte
from nanopnp.numerics.measures import AXISYMMETRIC, PLANAR, FixedCharge
from nanopnp.physics.interface import ModelSolution
from nanopnp.physics.registry import create
from nanopnp.post import qoi
from nanopnp.post.forces import (
    FORCE_ROUTE_TOLERANCE_N,
    AnalyteForces,
    ExtensionError,
    ForceAgreement,
    ForceComponents,
    ForceDisagreementError,
    ForceSurfaceError,
    axial_extension,
    check_extension,
    check_force_surface,
    domain_force,
    hydrodynamic_stress,
    maxwell_stress,
    reaction_force,
)

BODY_RADIUS_NM = 1.0


class TestAxialExtension:
    @pytest.fixture(scope="class")
    @classmethod
    def mesh(cls) -> object:
        geometry = AnalyteInBoxGeometry(SphereBody(radius_nm=BODY_RADIUS_NM), outer_radius_nm=10.0)
        return geometry.generate(maxh_nm=1.5, wall_h_nm=0.2)

    @pytest.fixture(scope="class")
    @classmethod
    def extension(cls, mesh: object) -> object:
        return axial_extension(mesh, inner_nm=1.0, outer_nm=3.0)

    def test_num28_extension_is_ez_on_the_body_and_zero_on_the_outer_boundary(
        self, extension: object, mesh: object
    ) -> None:
        check_extension(extension, mesh)

    def test_num28_check_extension_rejects_an_inverted_band(
        self, extension: object, mesh: object
    ) -> None:
        import ngsolve as ngs

        inverted = ngs.GridFunction(extension.space, name="w_inverted")
        inverted.Set(ngs.CF((0.0, 1.0)) - extension)
        with pytest.raises(ExtensionError) as raised:
            check_extension(inverted, mesh)
        assert "inverted" in str(raised.value)

    # QR-12
    def test_num28_check_extension_names_a_boundary_the_mesh_does_not_have(
        self, extension: object, mesh: object
    ) -> None:
        with pytest.raises(ExtensionError, match="no boundary matching 'no_such_body'"):
            check_extension(extension, mesh, body="no_such_body")

    def test_num28_domain_form_is_invariant_to_the_pressure_datum(
        self, extension: object, mesh: object
    ) -> None:
        import ngsolve as ngs

        fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
        gradient = ngs.grad(extension)
        divergence = AXISYMMETRIC.integrate(
            gradient[0, 0] + gradient[1, 1], mesh, definedon=fluid, what="the divergence of w"
        )
        scale = AXISYMMETRIC.integrate(
            ngs.sqrt(ngs.InnerProduct(gradient, gradient)),
            mesh,
            definedon=fluid,
            what="the magnitude of grad(w)",
        )
        assert abs(divergence) < 1e-10 * scale, (
            f"int div(w) r dr dz = {divergence:.3e} against a gradient scale of {scale:.3e}; "
            "the domain force then depends on the pressure datum, which VER-19 and VER-21 do "
            "not fix"
        )

    @pytest.mark.parametrize(
        ("inner_nm", "outer_nm"),
        [(2.0, 2.0), (3.0, 1.0), (-1.0, 2.0)],
        ids=["no width", "inverted ends", "negative inner"],
    )
    def test_num28_extension_rejects_a_shell_that_is_not_a_shell(
        self, mesh: object, inner_nm: float, outer_nm: float
    ) -> None:
        with pytest.raises(ExtensionError):
            axial_extension(mesh, inner_nm=inner_nm, outer_nm=outer_nm)


def test_num28_the_shell_may_cross_a_pore_mouth() -> None:
    import ngsolve as ngs

    pore = CylinderPore(pore_radius_nm=6.0, membrane_thickness_nm=13.0, reservoir_radius_nm=12.0)
    body = SphereBody(radius_nm=BODY_RADIUS_NM, z_nm=4.5)
    mesh = mesh_pore_with_analyte(PoreWithAnalyte(pore, body, analyte_h_nm=0.3), maxh_nm=2.0)
    assert "default" in mesh.GetBoundaries()

    extension = axial_extension(mesh, inner_nm=1.0, outer_nm=3.0)
    mouth = mesh.Boundaries("default")
    crossing = float(ngs.Integrate(ngs.InnerProduct(extension, extension), mesh, definedon=mouth))
    assert crossing > 1e-6, "the shell does not reach a mouth, so this pins nothing"


def test_num28_maxwell_stress_check_values() -> None:
    import ngsolve as ngs

    stress = maxwell_stress(ngs.CF((0.0, 1.0)), 2.0)
    mesh = ngs.Mesh(_unit_square())
    values = [float(ngs.Integrate(stress[i, j], mesh)) for i in range(2) for j in range(2)]
    assert values == pytest.approx([-1.0, 0.0, 0.0, 1.0], abs=1e-12)


def test_num28_hydrodynamic_stress_check_values() -> None:
    import ngsolve as ngs

    stress = hydrodynamic_stress(ngs.CF((0.0, 1.0, 0.0, 0.0), dims=(2, 2)), 5.0, 3.0)
    mesh = ngs.Mesh(_unit_square())
    values = [float(ngs.Integrate(stress[i, j], mesh)) for i in range(2) for j in range(2)]
    assert values == pytest.approx([-5.0, 3.0, 3.0, -5.0], abs=1e-12)


def _unit_square() -> object:
    from netgen.occ import OCCGeometry, Rectangle

    return OCCGeometry(Rectangle(1.0, 1.0).Face(), dim=2).GenerateMesh(maxh=2.0)


def test_num28_force_scale_is_eps_vt_squared_and_carries_no_length() -> None:
    small = Scales(length_nm=1.0, concentration_M=0.3)
    large = Scales(length_nm=10.0, concentration_M=0.3)
    assert small.force_N == pytest.approx(small.pressure_Pa * small.length_m**2, rel=1e-12)
    assert large.force_N == pytest.approx(small.force_N, rel=1e-12)
    assert small.force_N == pytest.approx(4.568e-13, rel=1e-3)
    assert small.summary()["force_N"] == small.force_N


def test_num27_the_azimuthal_factor_is_defined_in_one_place() -> None:
    from nanopnp.post import forces

    assert forces.TWO_PI is qoi.TWO_PI is AXISYMMETRIC.azimuthal_factor
    assert math.isclose(qoi.TWO_PI, 2.0 * math.pi, rel_tol=1e-15)


def test_num29_the_route_tolerance_is_a_fifth_of_a_force_unit() -> None:
    tolerance_N = FORCE_ROUTE_TOLERANCE_N
    assert tolerance_N == pytest.approx(1e-13)
    scales = Scales(length_nm=2.0, concentration_M=0.3)
    assert tolerance_N / scales.force_N == pytest.approx(0.219, abs=5e-4)


class TestForceAgreement:
    def test_num29_agreement_is_absolute_and_not_relative(self) -> None:
        agreement = ForceAgreement(
            domain=ForceComponents(em_N=10e-12, hd_N=-10.02e-12),
            surface=ForceComponents(em_N=10.05e-12, hd_N=-10.02e-12),
        )
        assert agreement.total_difference_N == pytest.approx(0.05e-12)
        agreement.check()

    def test_num29_a_disagreement_beyond_the_tolerance_raises(self) -> None:
        agreement = ForceAgreement(
            domain=ForceComponents(em_N=10e-12, hd_N=-10e-12),
            surface=ForceComponents(em_N=10.2e-12, hd_N=-10e-12),
        )
        with pytest.raises(ForceDisagreementError):
            agreement.check()

    def test_num29_the_message_names_all_three_routes(self) -> None:
        agreement = ForceAgreement(
            domain=ForceComponents(em_N=11e-12, hd_N=-10e-12),
            surface=ForceComponents(em_N=12e-12, hd_N=-10e-12),
            reaction_hd_N=-10e-12,
        )
        with pytest.raises(ForceDisagreementError) as raised:
            agreement.check()
        message = str(raised.value)
        for label in ("Domain (A)", "Surface (B)", "Reaction (C)"):
            assert label in message
        for value in ("+11.0000", "+12.0000", "-10.0000"):
            assert value in message
        assert "trapping landscape" in message
        assert raised.value.rule == ("NUM-28", "NUM-29", "RSK-04")

    def test_num29_route_c_is_the_oracle_of_the_hydrodynamic_split(self) -> None:
        agreement = ForceAgreement(
            domain=ForceComponents(em_N=15e-12, hd_N=-15e-12),
            surface=ForceComponents(em_N=15e-12, hd_N=-15e-12),
            reaction_hd_N=-10e-12,
        )
        assert agreement.total_difference_N == pytest.approx(0.0, abs=1e-18)
        assert agreement.hydrodynamic_difference_N == pytest.approx(5e-12)
        with pytest.raises(ForceDisagreementError):
            agreement.check()

    def test_num29_without_route_c_the_split_is_unchecked_and_says_so(self) -> None:
        agreement = ForceAgreement(
            domain=ForceComponents(em_N=15e-12, hd_N=-15e-12),
            surface=ForceComponents(em_N=16e-12, hd_N=-15e-12),
        )
        assert agreement.hydrodynamic_difference_N == 0.0
        with pytest.raises(ForceDisagreementError) as raised:
            agreement.check()
        assert "not taken" in str(raised.value)


# NUM-27
def test_fr25_the_summary_records_the_convention_and_the_routes() -> None:
    forces = AnalyteForces(
        forces=ForceComponents(em_N=10e-12, hd_N=-9e-12),
        dielectric_gradient_N=0.0,
        agreement=None,
    )
    record = forces.summary()
    assert record["two_pi_included"] is True
    assert record["routes_checked"] is False
    assert record["total_N"] == pytest.approx(1e-12)
    assert forces.total_N == pytest.approx(1e-12)
    assert "route_agreement" not in record

    checked = AnalyteForces(
        forces=forces.forces,
        dielectric_gradient_N=0.0,
        agreement=ForceAgreement(domain=forces.forces, surface=forces.forces),
    )
    assert checked.summary()["routes_checked"] is True
    assert "route_agreement" in checked.summary()


def test_num28_a_model_without_a_flow_block_has_no_hydrodynamic_force() -> None:
    solution = ModelSolution(model=create("pnp"), space=None, state=None)
    with pytest.raises(InvalidValueError) as raised:
        reaction_force(solution, measures=AXISYMMETRIC)
    assert "no flow block" in str(raised.value)


def test_num27_the_forces_refuse_the_planar_measure_rather_than_put_two_pi_on_it() -> None:
    solution = ModelSolution(model=create("pnp-ns"), space=None, state=None)
    with pytest.raises(InvalidValueError, match="axisymmetric measure alone"):
        domain_force(solution, PLANAR, extension=None)
    with pytest.raises(InvalidValueError, match="axisymmetric measure alone"):
        reaction_force(solution, measures=PLANAR)


# NUM-25
def test_num28_the_reaction_route_needs_the_residual_the_solve_assembled() -> None:
    solution = ModelSolution(model=create("pnp-ns"), space=None, state=None)
    with pytest.raises(InvalidValueError, match="no residual form"):
        reaction_force(solution, measures=AXISYMMETRIC)


# VER-70
def test_qr12_the_boundary_checks_of_the_force_routes_refuse_what_a_nan_would_pass() -> None:
    import ngsolve as ngs

    from nanopnp.post.forces import _boundary_region, _check_fluid_side, _oriented_normal

    mesh = mesh_cylinder_pore(
        CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0),
        maxh_nm=4.0,
        wall_h_nm=1.0,
    )
    with pytest.raises(InvalidValueError, match="no boundary matching"):
        _boundary_region(mesh, "no-such-boundary")
    region, arc = _boundary_region(mesh, "wall")
    assert arc > 0.0
    with pytest.raises(ComputedValueError, match="cannot orient the normal"):
        _oriented_normal(mesh, region, float("nan"))
    with pytest.raises(ComputedValueError, match="solid side"):
        _check_fluid_side(mesh, ngs.CF(1.0), ngs.CF(1.0), region, float("nan"))


def _body_in(*neighbours: str) -> MeshData:
    # A square body of two triangles whose bottom, right, top and left edges each meet one triangle.
    vertices = [(1, 1), (2, 1), (2, 2), (1, 2), (1.5, 0), (3, 1.5), (1.5, 3), (0.5, 1.5)]
    triangles = [(0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 5, 2), (2, 6, 3), (3, 7, 0)]
    names = sorted({"analyte", *neighbours})
    material = [names.index("analyte")] * 2 + [names.index(n) for n in neighbours]
    return MeshData(
        vertices=np.array(vertices, dtype=float),
        triangles=np.array(triangles),
        triangle_material=np.array(material),
        materials=tuple(names),
        edges=np.array([(0, 1), (1, 2), (2, 3), (3, 0)]),
        edge_group=np.zeros(4, dtype=int),
        boundaries=("analyte",),
    )


def test_num29_a_force_surface_meeting_two_materials_is_refused() -> None:
    one_fluid = _body_in("electrolyte", "electrolyte", "electrolyte", "electrolyte")
    assert check_force_surface(one_fluid) == ("analyte", "electrolyte")
    # The fluid's three domain names are one material, so a body straddling the seam between
    # the lumen and a reservoir is orientable and is not refused.
    straddling = _body_in("cis", "electrolyte", "trans", "electrolyte")
    assert check_force_surface(straddling) == ("analyte", "electrolyte")
    # A fluid on one side and a solid on the other is the pair the gate is for.
    with pytest.raises(ForceSurfaceError) as raised:
        check_force_surface(_body_in("membrane", "electrolyte", "electrolyte", "electrolyte"))
    message = str(raised.value)
    assert "analyte | membrane" in message and "analyte | electrolyte" in message
    with pytest.raises(ForceSurfaceError, match="no boundary matching"):
        check_force_surface(one_fluid, "wall")


FLUID_BOUNDARIES = "analyte|outer"
SPLIT_VARIANTS: dict[str, tuple[dict[str, bool], bool, bool, bool]] = {
    "default": ({}, False, False, False),
    "no inertia": ({"inertia": False}, False, False, False),
    "dielectric switch": ({"dielectric_gradient_forces": True}, False, False, False),
    "solid fraction, switch off": ({}, True, False, False),
    "solid fraction, switch on": ({"dielectric_gradient_forces": True}, True, False, False),
    "permittivity wall fit, switch off": ({}, False, True, False),
    "permittivity wall fit, switch on": ({"dielectric_gradient_forces": True}, False, True, False),
    "fixed charge in the fluid": ({}, False, False, True),
}


@pytest.fixture(scope="module")
def sphere_in_a_box() -> tuple[object, object, object]:
    import ngsolve as ngs

    geometry = AnalyteInBoxGeometry(SphereBody(radius_nm=2.0), outer_radius_nm=12.0)
    mesh = geometry.generate(maxh_nm=1.5, wall_h_nm=0.4)
    fraction = ngs.GridFunction(ngs.H1(mesh, order=2))
    fraction.Set(0.4 * ngs.exp(-((ngs.x * ngs.x + ngs.y * ngs.y) / 16.0)))
    return mesh, axial_extension(mesh, inner_nm=1.0, outer_nm=4.0), fraction


def _smooth_solution(
    mesh: object,
    solid: object,
    *,
    corrections: str = "willems2020_nacl",
    distance: object = None,
    fixed_charge: FixedCharge | None = None,
    **options: bool,
) -> ModelSolution:
    import ngsolve as ngs

    from nanopnp.mesh.primitives import CoupledBoundaries
    from nanopnp.physics.coefficients import SATURATED_WALL_DISTANCE_NM

    model = create(
        "epnp-ns",
        concentration_M=0.1,
        solid_permittivities={"analyte": 20.0},
        corrections=corrections,
        **options,
    )
    boundaries = CoupledBoundaries(
        potential=FLUID_BOUNDARIES,
        concentration=FLUID_BOUNDARIES,
        velocity=FLUID_BOUNDARIES,
        velocity_axis="axis",
    )
    space = model.space(mesh, boundaries)
    state = ngs.GridFunction(space)
    r, z = ngs.x, ngs.y
    values = {
        POTENTIAL: 0.3 * ngs.sin(0.7 * z) * (1.0 + 0.1 * r * r),
        "c_Na+": 1.0 + 0.2 * ngs.cos(0.5 * z) * (1.0 - 0.005 * r * r),
        "c_Cl-": 1.0 - 0.15 * ngs.sin(0.4 * z) * (1.0 + 0.005 * r * r),
        VELOCITY: ngs.CF((0.02 * r * ngs.cos(0.3 * z), 0.04 * (1.0 - 0.1 * r * r))),
        PRESSURE: 0.01 * ngs.sin(0.6 * z) * (1.0 + 0.2 * r * r),
    }
    for field, component in zip(model.fields, state.components, strict=True):
        component.Set(values[field.name])
    return ModelSolution(
        model=model,
        space=space,
        state=state,
        wall_distance_nm=SATURATED_WALL_DISTANCE_NM if distance is None else distance,
        solid_fraction=solid,
        solid_fraction_gradient=None if solid is None else ngs.grad(solid),
        fixed_charge=fixed_charge,
    )


@pytest.mark.parametrize("variant", list(SPLIT_VARIANTS))
def test_ver81_the_force_split_reads_each_density_in_force(
    sphere_in_a_box: tuple[object, object, object], permittivity_wall_fit: Path, variant: str
) -> None:
    # A permittivity wall fit whose gradient the dielectric density leaves out gives a split
    # that looks plausible and is wrong: it no longer sums to the Maxwell stress's work.
    import ngsolve as ngs

    from nanopnp.post.forces import dielectric_gradient_residual
    from tests.conftest import PERMITTIVITY_WALL_FIT

    mesh, extension, fraction = sphere_in_a_box
    options, solid, wall, charged = SPLIT_VARIANTS[variant]
    fixed = None
    if charged:
        profile = ngs.exp(-(ngs.x * ngs.x + (ngs.y + 3.0) * (ngs.y + 3.0)))
        fixed = FixedCharge(0.5 * profile, None)
    distance = None
    if wall:
        distance = ngs.GridFunction(ngs.H1(mesh, order=2))
        distance.Set(0.2 + 0.05 * ngs.x * ngs.x + 0.02 * ngs.y * ngs.y)
    solution = _smooth_solution(
        mesh,
        fraction if solid else None,
        corrections=str(permittivity_wall_fit) if wall else "willems2020_nacl",
        distance=distance,
        fixed_charge=fixed,
        **options,
    )
    model = solution.model
    functions = {field.name: solution.solved(field.name) for field in model.fields}
    variables = model.concentration_variables(functions)
    coefficients = model.coefficients(variables, solution.wall_distance_nm)
    velocity, field = functions[VELOCITY], ngs.grad(functions[POTENTIAL])

    # PHY-08, PHY-23 and the inertia written here, from the coefficients alone.
    charge = sum(
        (
            float(coefficients.electrolyte.ion(name).valence) * variables.values[name]
            for name in model.species
        ),
        ngs.CF(0.0),
    )
    fluid_permittivity = coefficients.relative_permittivity()
    fluid_gradient = sum(
        (
            fluid_permittivity.Diff(variables.variables[name]) * variables.gradients[name]
            for name in variables.values
        ),
        ngs.CF((0.0, 0.0)),
    )
    wall_gradient = ngs.CF((0.0, 0.0))
    if wall:
        # eps~_r = eps~_c(<c>) (1 - exp(-P1 (d + P2))), so d(eps~_r)/dd = eps~_r P1 e / (1 - e).
        decay = ngs.exp(-PERMITTIVITY_WALL_FIT["P1"] * (distance + PERMITTIVITY_WALL_FIT["P2"]))
        wall_gradient = (
            fluid_permittivity
            * PERMITTIVITY_WALL_FIT["P1"]
            * decay
            / (1.0 - decay)
            * ngs.grad(distance)
        )
        fluid_gradient = fluid_gradient + wall_gradient
    if solid:
        blend = model.solid_blend(mesh, fraction, ngs.grad(fraction))
        permittivity_gradient = (
            (1.0 - fraction) * fluid_gradient
            + (blend.solid_permittivity - fluid_permittivity) * ngs.grad(fraction)
            + fraction * blend.solid_gradient
        )
    else:
        permittivity_gradient = fluid_gradient
    densities = {
        "inertia": -coefficients.reynolds
        * coefficients.mass_density()
        * (ngs.grad(velocity) * velocity),
        "ionic": -coefficients.screening * charge * field,
        "dielectric": -0.5 * ngs.InnerProduct(field, field) * permittivity_gradient,
        "pore": -(ngs.CF(0.0) if fixed is None else fixed.density) * field,
    }
    in_force = {
        "inertia": model.inertia,
        "ionic": True,
        "dielectric": model.dielectric_gradient_forces,
        # NUM-28's f_pore: the momentum does not carry it, so F^hd takes no consistency term.
        "pore": False,
    }

    fluid = mesh.Materials(model.fluid)
    scale = 2.0 * math.pi * model.scales.force_N

    def work(integrand: object) -> float:
        return scale * AXISYMMETRIC.integrate(integrand, mesh, definedon=fluid, what="a work")

    works = {name: work(ngs.InnerProduct(f, extension)) for name, f in densities.items()}
    viscous = hydrodynamic_stress(
        ngs.grad(velocity), solution.component(PRESSURE), coefficients.viscosity()
    )
    stress_work = -work(ngs.InnerProduct(viscous, ngs.grad(extension)))
    medium = model.relative_permittivity(solution)
    maxwell = -work(ngs.InnerProduct(maxwell_stress(field, medium), ngs.grad(extension)))

    forces = domain_force(solution, AXISYMMETRIC, extension)
    omitted = dielectric_gradient_residual(solution, AXISYMMETRIC, extension)
    hd = stress_work + sum(works[name] for name in works if in_force[name])
    em = maxwell - works["ionic"] - works["dielectric"] - works["pore"]
    assert abs(forces.hd_N - hd) <= 1e-12 * abs(hd)
    assert abs(forces.em_N - em) <= 1e-12 * abs(em)
    if model.dielectric_gradient_forces:
        assert omitted == 0.0
    else:
        assert abs(omitted + works["dielectric"]) <= 1e-12 * abs(works["dielectric"])
    # Each density must move its half, or the agreements above would hold without it.
    assert abs(works["inertia"]) > 1e-9 * abs(hd)
    assert abs(works["dielectric"]) > 1e-9 * abs(em)
    if charged:
        assert abs(works["pore"]) > 1e-3 * abs(em)
    if wall:
        wall_work = work(-0.5 * ngs.InnerProduct(field, field) * (wall_gradient * extension))
        assert abs(wall_work) > 1e-3 * abs(works["dielectric"])
