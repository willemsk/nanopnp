"""VER-59: 2WCD's charged walk with the ion-exclusion shell and a derived chi."""

from __future__ import annotations

import logging
import math
from typing import TYPE_CHECKING

import pytest

from nanopnp import Case, Session
from nanopnp.core.stages import walk_order
from nanopnp.io.store import Store
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.validation.runs import ReopenedRun, reopen

pytestmark = pytest.mark.nightly

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from conftest import Exclusion2WCD, NumberStability, Prepared2WCD, Seed2WCD

logger = logging.getLogger(__name__)

STRUCTURE = """\
structure:
  source: {{path: {pdb}}}
  symmetry: {{point_group: C12}}
"""

SOLVE_CASE = """\
schema: nanopnp/case/v0.10
name: 2wcd-shell-solve
{structure}{geometry}electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: 0.15
  parameters: willems2020_nacl
  corrections:
    diffusivity:  {{model: none}}
    mobility:     {{model: none}}
    viscosity:    {{model: none}}
    permittivity: {{model: none}}
    density:      {{model: none}}
    steric:       {{model: none}}
boundary_conditions: {{bias_V: 0.05, ground: cis}}
physics:
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{protein: 20.0, membrane: 3.2}}
numerics:
  continuation: none
  mesh: {{size_scale: 4.0}}
{charge}outputs: [current]
"""


def _solid_gradient_force_pN(run: ReopenedRun) -> float:
    # REV-257: the axial force of the blend's new part, chi grad(eps_p), on the run's state, over
    # every material: zero in each solid, where grad(eps_p) is, and in the electrolyte, where chi
    # is, so it is the exclusion layer's.
    import ngsolve as ngs

    solution = run.solution
    model = solution.model
    mesh = solution.space.mesh
    solid = model.solid_blend(mesh, solution.solid_fraction, solution.solid_fraction_gradient)
    assert solid is not None, "the walk's solve carries no solid fraction"
    field = ngs.grad(solution.potential)
    density = -0.5 * ngs.InnerProduct(field, field) * solid.chi * solid.solid_gradient[1]
    order = int(run.resolved.model_options.get("order", AXISYMMETRIC.element_order))
    work = AXISYMMETRIC.at_order(order).integrate(density, mesh, what="the chi grad(eps_p) force")
    return 2.0 * math.pi * model.scales.force_N * work * 1e12


@pytest.fixture(scope="module")
def registered(
    prepared_2wcd: Prepared2WCD,
    seeded_2wcd: Seed2WCD,
    seeded_protonated_2wcd: Callable[[Path], Path],
    tmp_path_factory: pytest.TempPathFactory,
):  # type: ignore[no-untyped-def]
    root = tmp_path_factory.mktemp("2wcd-shell-walk")
    store = Store(seeded_protonated_2wcd(root / "store"))
    structure = STRUCTURE.format(pdb=prepared_2wcd.path)
    return root, store, structure, seeded_2wcd.geometry


def test_ver59_2wcd_with_the_shell_and_a_derived_chi_walks_to_the_report(  # type: ignore[no-untyped-def]
    registered, number_stability: NumberStability, exclusion_2wcd: Exclusion2WCD
) -> None:
    root, store, structure, geometry = registered
    case = root / "solve.case.yaml"
    charge = (
        f"charge: {{exclusion_offset_nm: {exclusion_2wcd.offset_nm}, "
        f"dielectric_transition_nm: {exclusion_2wcd.delta_nm}}}\n"
    )
    case.write_text(
        SOLVE_CASE.format(structure=structure, geometry=geometry, charge=charge),
        encoding="utf-8",
    )
    result = Session(store, workspace=root / "work").run(Case.load(case))
    assert [record.name for record in result.stages] == list(walk_order())
    stage7 = result.artefacts["charge"]
    assert stage7.inputs["region"] == result.artefacts["region"].hash
    assert stage7.parameters["fields"]["eps_r"]["source"] == "derived"  # type: ignore[index]
    record = stage7.summary["eps_r"]
    means = {mean["material"]: mean for mean in record["material_means"]}  # type: ignore[index]
    assert means["exclusion"]["mean"] < 0.5
    assert means["protein"]["mean"] >= 0.9
    assert means["electrolyte"]["mean"] <= 0.1
    manifest = result.manifest
    paths = {deviation.path for deviation in manifest.deviations}
    assert {"charge.exclusion_offset_nm", "charge.dielectric_transition_nm"} <= paths
    sources = {deviation.source for deviation in manifest.contributed_deviations}
    assert "mesh material 'exclusion'" in sources
    assert "inputs.eps_r" not in sources
    assert manifest.charge["eps_r"]["source"] == "derived"  # type: ignore[index]
    # VER-62 (G10): the walk with both switches on holds the golden of v0.4.0's tree.
    number_stability(
        "2wcd-shell",
        manifest.geometry_and_mesh["content_hash"],  # type: ignore[arg-type]
        result.quantities,
        {"q_mesh_e": manifest.charge["charge"]["conservation"]["q_mesh_e"]},  # type: ignore[index]
    )
    logger.info(
        "VER-59 2WCD charged walk with a = %g nm and delta = %g nm at size_scale 4 (%d "
        "elements): chi means %s; currents %s A; stage times %s s",
        exclusion_2wcd.offset_nm,
        exclusion_2wcd.delta_nm,
        result.artefacts["mesh"].summary["elements"],
        {name: round(mean["mean"], 5) for name, mean in means.items()},
        result.quantities["currents_A"],
        {record.name: round(record.seconds, 2) for record in result.stages},
    )
    logger.info(
        "REV-257 2WCD: the axial force of chi grad(eps_p) outside the solids is %+.6e pN",
        _solid_gradient_force_pN(reopen(result.directory, store=store)),
    )
