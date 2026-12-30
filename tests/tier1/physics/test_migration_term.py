"""Migration as a term of its own with a switch, which changes nothing while it is on (VER-133)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import ngsolve as ngs
import numpy as np
import pytest
import yaml

from nanopnp.core.hashing import content_hash
from nanopnp.geometry.pore import CylinderPore
from nanopnp.io.artefact import CASE_SCHEMA, SOLUTION_SCHEMA, CaseArtefact
from nanopnp.io.case import CaseValidationError
from nanopnp.io.defaults import deviations
from nanopnp.io.models import read_model_file
from nanopnp.io.switches import in_force
from nanopnp.materials.electrolyte import CorrectionSwitches, Electrolyte
from nanopnp.mesh.primitives import mesh_cylinder_pore
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics import kernel, nernst_planck
from nanopnp.physics.coupled import MIGRATION, applies_force, coupled_slots, term
from nanopnp.physics.coupled_model import CoupledModel
from nanopnp.physics.registry import create, declaration
from nanopnp.physics.terms import Written, written
from nanopnp.pipeline.case import loads_case, resolve
from tests.tier1.physics.test_kernel import _applied, _slot_vectors
from tests.tier1.pipeline.test_case_terms import _text, _without

NERNST_PLANCK = "Nernst\N{EN DASH}Planck"
ROUND_OFF = 1.0e-12

# Both parts of the flux that the switch separates, in one term, as the model stated them before.
TOGETHER = kernel.KernelTerm(
    NERNST_PLANCK,
    "PHY-04",
    term(NERNST_PLANCK).display,
    contributions=(kernel.Contribution(kernel.FLUX, nernst_planck.diffusion),),
    drift=nernst_planck.migration_drift,
)


@pytest.fixture(scope="module")
def mesh() -> ngs.Mesh:
    return mesh_cylinder_pore(
        CylinderPore(pore_radius_nm=2.0, membrane_thickness_nm=6.0, reservoir_radius_nm=10.0),
        maxh_nm=4.0,
        check_quality=False,
    )


def _random(
    mesh: ngs.Mesh, **options: str | bool
) -> tuple[CoupledModel, ngs.FESpace, ngs.GridFunction]:
    model = create("epnp-ns", concentration_M=0.1, stabilisation="supg", **options)
    assert isinstance(model, CoupledModel)
    space = model.space(mesh)
    state = ngs.GridFunction(space)
    draw = np.random.default_rng(1127)
    for field, component in zip(model.fields, state.components, strict=True):
        # A concentration stays positive, and near the bulk the packing fraction stays below one.
        middle = 1.0 if field.name.startswith("c_") and not model.log_variables else 0.0
        values = component.vec.FV().NumPy()
        values[:] = middle + 0.05 * draw.uniform(-1.0, 1.0, values.size)
    return model, space, state


@pytest.mark.parametrize("log_variables", [False, True], ids=["primitive", "log"])
@pytest.mark.parametrize("migration", [True, False], ids=["with", "without"])
def test_ver133_the_split_assembles_what_one_term_of_both_parts_did(
    mesh: ngs.Mesh, migration: bool, log_variables: bool
) -> None:
    model, space, state = _random(mesh, migration=migration, log_variables=log_variables)
    names = [each.name for each in model.terms_in_force()]
    assert (MIGRATION in names) is migration
    one = TOGETHER if migration else replace(TOGETHER, drift=None)
    before = replace(
        model,
        terms=tuple(
            one if each.name == NERNST_PLANCK else each
            for each in model.terms
            if each.name != MIGRATION
        ),
    )
    split = _slot_vectors(model, space, state, model.terms_in_force())
    whole = _slot_vectors(before, space, state, before.terms_in_force())
    assert split.keys() == whole.keys()
    ions = [name for name in split if name.startswith((kernel.FLUX, "streamline"))]
    assert len(ions) == 2 * len(model.species)
    for name in split:
        largest = np.max(np.abs(whole[name]))
        assert np.max(np.abs(split[name] - whole[name])) <= ROUND_OFF * largest, name


def _equations(model: str, **away: bool) -> dict[str, Written]:
    declared = declaration(model)
    flows = model != "pnp"
    values = {
        "flow": flows,
        "variable_density": flows,
        "inertia": flows,
        **away,
    }
    shown = written(
        declared.terms,
        lambda each: in_force(each.name, values),
        forces=[each.name for each in declared.kernel_terms if applies_force(each)],
    )
    return {each.declared.name: each for each in shown}


_LEFT = r"\begin{aligned} \nabla \cdot \mathbf{J}_i &= 0, \\ \mathbf{J}_i &= -\bigl["
_CLAMPED = (
    r" Each $c_i$ is clamped to $[10^{-6}\,\mathrm{M}, c_{\max}]$ before $\langle c \rangle$ is "
    r"formed. A correction with its bulk part off, or no bulk fit, has $f^c = 1$, and with its "
    r"wall part off, or no wall fit, $f^w = 1$."
)

# As the library wrote them before migration was a term of its own.
FLUX_AS_WRITTEN = {
    "epnp-ns": _LEFT
    + r"D_i(\langle c \rangle, d)\, \nabla c_i + z_i\, \mu_i(\langle c \rangle, d)\, c_i \nabla "
    r"\phi \\ &\qquad + D_i(\langle c \rangle, d)\, \beta_i\, c_i - \mathbf{u}\, c_i\bigr] "
    r"\end{aligned}",
    "pnp-ns": _LEFT
    + r"D_i^0\, \nabla c_i + z_i\, \mu_i^0\, c_i \nabla \phi - \mathbf{u}\, c_i\bigr] "
    r"\end{aligned}",
    "pnp": _LEFT
    + r"D_i(\langle c \rangle, d)\, \nabla c_i + z_i\, \mu_i(\langle c \rangle, d)\, c_i \nabla "
    r"\phi \\ &\qquad + D_i(\langle c \rangle, d)\, \beta_i\, c_i\bigr] \end{aligned}",
}
NOTES_AS_WRITTEN = {
    "epnp-ns": (
        (),
        (r"$X$ is $D_i$, $\mu_i$, $\varepsilon_{r,f}$, $\eta$ and $\varrho$." + _CLAMPED,),
    ),
    "pnp-ns": ((), ("The model reads no correction and no steric flux.",)),
    "pnp": (
        (r"The model solves no flow: $\mathbf{u} \equiv \mathbf{0}$.",),
        (r"$X$ is $D_i$, $\mu_i$ and $\varepsilon_{r,f}$." + _CLAMPED,),
    ),
}


@pytest.mark.parametrize("model", list(FLUX_AS_WRITTEN))
def test_ver133_the_equations_with_migration_on_are_those_written_before_the_split(
    model: str,
) -> None:
    found = _equations(model)
    corrections = "No corrections" if model == "pnp-ns" else "Corrections"
    assert found[NERNST_PLANCK].equation == FLUX_AS_WRITTEN[model]
    assert (found[NERNST_PLANCK].notes, found[corrections].notes) == NOTES_AS_WRITTEN[model]
    assert found[NERNST_PLANCK].joined[0].name == MIGRATION
    assert found[NERNST_PLANCK].declared.part == "Diffusion"

    off = _equations(model, migration=False)
    assert r"\nabla \phi" not in off[NERNST_PLANCK].equation
    assert r"\nabla c_i" in off[NERNST_PLANCK].equation
    # Nothing reads the mobility without the drift.
    assert r"\mu_i" not in "".join(off[corrections].notes)


# Recorded on the tree before the switch existed: every term of epnp-ns but Advection, listed.
# Recorded again at the solve's revision 3 (WP12.01): it was 6e6c3d0b5946... at revision 2, without
# the logarithms that the case now solves for by default.
COMPOSED_KEY = "7c86d2820526e09cb27b18fcc70d80292aa94164f546f5f6aa08a21bb90b4786"


def test_ver133_a_case_that_lists_its_terms_keeps_its_solve_key_while_migration_is_on() -> None:
    listed = _without("epnp-ns", "Advection")
    assert MIGRATION in listed
    resolved = resolve(loads_case(_text("epnp-ns", listed)))
    assert content_hash(SOLUTION_SCHEMA, resolved.solve_provenance) == COMPOSED_KEY


def _case(migration: bool | None, model: str = "epnp-ns", continuation: str = "none") -> str:
    said = "" if migration is None else f", migration: {str(migration).lower()}"
    flow = "" if model == "epnp-ns" else ", flow: false, variable_density: false, inertia: false"
    solids = "" if model.startswith("pb") else ", solid_permittivities: {membrane: 3.2}"
    text = _text("epnp-ns").replace(
        "{model: epnp-ns, solid_permittivities: {membrane: 3.2}}",
        f"{{model: {model}{solids}{flow}{said}}}",
    )
    outputs = "[current]" if model == "epnp-ns" else "[]"
    return text.replace("outputs: [current]", f"outputs: {outputs}").replace(
        "continuation: none", f"continuation: {continuation}"
    )


def test_ver133_migration_off_is_one_deviation_and_the_ladder_refuses_it() -> None:
    unset, on, off = (loads_case(_case(value)) for value in (None, True, False))
    assert CaseArtefact(on).hash == CaseArtefact(unset).hash != CaseArtefact(off).hash
    assert deviations(on) == deviations(unset)
    gained = {each.path for each in deviations(off)} - {each.path for each in deviations(on)}
    assert gained == {"physics.migration"}
    assert resolve(on).solve_provenance == resolve(unset).solve_provenance
    assert resolve(off).solve_provenance["model_options"]["migration"] is False

    resolve(loads_case(_case(True, continuation="default_ladder")))
    with pytest.raises(CaseValidationError, match=r"ladder ignores physics\.migration"):
        resolve(loads_case(_case(False, continuation="default_ladder")))


def test_ver133_an_earlier_documents_refusal_names_each_list_of_terms_without_migration(
    tmp_path: Path,
) -> None:
    # Told of its identifier alone, a reader would next meet the refusal of the list.
    listed = _without("epnp-ns", "Advection")
    before = [name for name in listed if name != MIGRATION]
    earlier = _text("epnp-ns", before).replace(CASE_SCHEMA, "nanopnp/case/v0.8")
    add = "add Migration after Nernst\N{EN DASH}Planck in "
    with pytest.raises(CaseValidationError) as refused:
        loads_case(earlier)
    assert f"{add}physics.terms. " in str(refused.value)
    with pytest.raises(CaseValidationError) as named:
        loads_case(_text("epnp-ns", listed).replace(CASE_SCHEMA, "nanopnp/case/v0.8"))
    assert MIGRATION not in str(named.value)
    # Under today's identifier the list says what it lacks, and the refusal says what to do.
    with pytest.raises(CaseValidationError, match=r"set physics\.migration to bring it in"):
        resolve(loads_case(earlier.replace("nanopnp/case/v0.8", CASE_SCHEMA)))
    resolve(loads_case(_text("epnp-ns", listed)))

    path = tmp_path / "taken.yaml"
    values = {"physics": {"model": "epnp-ns", "terms": before}}
    body = {
        "schema": "nanopnp/physics-model/v0.8",
        "name": "taken",
        "origin": {"library": "user", "name": "taken", "version": 1, "values": values},
        **values,
    }
    path.write_text(yaml.safe_dump(body), encoding="utf-8")
    with pytest.raises(CaseValidationError) as model:
        read_model_file("physics", path)
    assert f"{add}physics.terms and in origin.values.physics.terms. " in str(model.value)


def test_ver133_a_reversal_potential_that_no_bias_reaches_is_refused_before_the_solve() -> None:
    def between(**away: str) -> None:
        text = _case(False).replace("outputs: [current]", "outputs: [reversal_potential]")
        for old, new in away.items():
            assert old in text
            text = text.replace(old, new)
        body = yaml.safe_load(text)
        body["electrolyte"]["trans_concentration_M"] = 0.3
        body["electrolyte"]["corrections"] = {"permittivity": {"model": "willems2020_nacl"}}
        resolve(loads_case(yaml.safe_dump(body)))

    with pytest.raises(CaseValidationError, match="no bias brings the current"):
        between()
    between(**{"migration: false": "migration: true"})
    between(**{"migration: false": "migration: false, dielectric_gradient_forces: true"})


@pytest.mark.parametrize("model", ["pb", "pb-linear", "poisson"])
def test_ver133_an_electrostatic_model_reads_a_case_without_the_switch_and_refuses_it_off(
    model: str,
) -> None:
    resolve(loads_case(_case(None, model)))
    with pytest.raises(CaseValidationError, match=r"accepts physics\.migration: true only"):
        resolve(loads_case(_case(False, model)))


@pytest.mark.parametrize("mode", ["supg", "willems2020"])
def test_ver133_with_no_drift_in_force_the_wind_and_its_stabilisation_vanish(
    mesh: ngs.Mesh, mode: str
) -> None:
    electrolyte = Electrolyte.from_parameter_file(
        switches=replace(CorrectionSwitches.for_model("willems2020_nacl"), steric="none")
    )
    model = CoupledModel(
        electrolyte=electrolyte,
        concentration_M=0.1,
        flow=False,
        variable_density=False,
        inertia=False,
        migration=False,
        stabilisation=mode,
    )
    space = model.space(mesh)
    state = ngs.GridFunction(space)
    r, z = ngs.x, ngs.y
    state.components[0].Set(0.3 * ngs.sin(0.7 * z) * (1.0 + 0.1 * r * r))
    for component in state.components[1:]:
        component.Set(1.0 + 0.2 * ngs.cos(0.5 * z))
    assert kernel.wind_text(model.terms_in_force()) == "0"

    fluid = mesh.Materials(model.fluid)
    peclet = model.cell_peclet(state, AXISYMMETRIC, 1.0)
    for name in model.species:
        # The magnitude is floored inside its root, far below any speed that a solve gives.
        assert ngs.Integrate(peclet[name], mesh, definedon=fluid) <= 1.0e-20

    context = model.context(
        mesh,
        AXISYMMETRIC,
        trial=dict(zip((f.name for f in model.fields), space.TrialFunction(), strict=True)),
        tests=dict(zip((f.name for f in model.fields), space.TestFunction(), strict=True)),
    )
    slots = coupled_slots(model.species, [f.name for f in model.fields], None, ())
    found = dict(kernel.integrals(model.terms_in_force(), slots, context))
    vectors = {name: _applied(space, integral, state) for name, integral in found.items()}
    transport = [name for name in vectors if name.startswith(("streamline", "crosswind"))]
    assert len(transport) == len(model.species) * (1 if mode == "supg" else 2)
    for name in transport:
        assert np.max(np.abs(vectors[name])) == 0.0, name
    assert np.max(np.abs(vectors[f"{kernel.FLUX}:{model.species[0]}"])) > 0.0
