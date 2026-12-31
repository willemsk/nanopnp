"""IF-03, FR-26 and VER-09: the case schema, its diagnostics and its round trip."""

import re
from pathlib import Path

import pytest
import yaml

from nanopnp.core.errors import EXIT_CASE
from nanopnp.core.paths import correction_file
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import (
    CaseValidationError,
    UnsupportedCaseSection,
    dump_case,
)
from nanopnp.io.switches import SWITCHES
from nanopnp.pipeline.case import (
    load_case,
    loads_case,
    resolve,
)

REFERENCE_CASE = """
schema: nanopnp/case/v0.10
name: clya-wt-1M-100mV

inputs:
  mesh: {path: clya.msh, format: msh41,
         groups: {pore: pore, membrane: membrane, reservoir: bulk}}

electrolyte:
  species: [{name: Na+, z: +1}, {name: Cl-, z: -1}]
  concentration_M: 1.0
  temperature_K: 298.15
  parameters: willems2020_nacl
  driver: average
  corrections:
    diffusivity:  {model: willems2020_nacl, wall: true, concentration: true}
    mobility:     {model: willems2020_nacl, wall: true, concentration: true}
    viscosity:    {model: willems2020_nacl, wall: true, concentration: true}
    permittivity: {model: willems2020_nacl}
    density:      {model: willems2020_nacl}
    steric:       {model: borukhov, a_ion_nm: 0.50, a_water_nm: 0.311}

boundary_conditions:
  bias_V: 0.100
  ground: cis
  walls: {ion_flux: no_flux, slip: no_slip}

physics:
  model: epnp-ns
  flow: true
  variable_density: true
  inertia: true
  dielectric_gradient_forces: false

numerics:
  elements: {phi: P2, c: P2, u: P2, p: P1}
  mesh: {backend: netgen, wall_h_nm: auto, boundary_layer: false}
  nonlinear: {strategy: newton, damping: residual, max_iter: 100, rtol: 1e-6}
  continuation: default_ladder
  stabilisation: none
  wall_distance: {sources: wall, max_distance_nm: 3.0}
  linear: {solver: umfpack}

outputs: [current, transport_numbers, rectification, eof_rate, analyte_force, fields]
"""
"""The section 5.3.1 example, less the sections v0.3 and v0.4 own."""


@pytest.fixture
def case_file(tmp_path: Path) -> Path:
    path = tmp_path / "clya.yaml"
    path.write_text(REFERENCE_CASE, encoding="utf-8")
    return path


# FR-26
def test_ver09_round_trip_preserves_the_case_hash_and_the_resolved_run(
    case_file: Path, tmp_path: Path
) -> None:
    first = load_case(case_file)
    written = dump_case(first, tmp_path / "written.yaml")
    second = load_case(written)

    assert CaseArtefact(first).hash == CaseArtefact(second).hash
    assert resolve(first).provenance == resolve(second).provenance
    assert written.read_text(encoding="utf-8") != case_file.read_text(encoding="utf-8")


REFORMATTED_CASE = """
# The same run, written by a different hand: keys reordered, flow style where the
# reference uses block, `1` for `1.0`, quoted scalars, and a comment on every line
# that carries a decision. None of it changes the run.
name: clya-wt-1M-100mV
schema: 'nanopnp/case/v0.10'

outputs:
  - current
  - transport_numbers
  - rectification
  - eof_rate
  - analyte_force
  - fields

numerics:
  linear: {solver: umfpack}
  wall_distance: {max_distance_nm: 3, sources: 'wall'}   # PHY-02
  stabilisation: none
  continuation: default_ladder
  nonlinear:
    rtol: 0.000001
    max_iter: 100
    damping: residual
    strategy: newton
  mesh: {boundary_layer: false, wall_h_nm: auto, backend: netgen}
  elements: {p: P1, u: P2, c: P2, phi: P2}

physics: {dielectric_gradient_forces: false, inertia: true,
          variable_density: true, flow: true, model: 'epnp-ns'}

boundary_conditions:
  walls: {slip: no_slip, ion_flux: no_flux}
  ground: cis
  bias_V: 0.1

electrolyte:
  corrections:
    steric:       {a_water_nm: 0.311, a_ion_nm: 0.5, model: borukhov}
    density:      {model: willems2020_nacl}
    permittivity: {model: willems2020_nacl}
    viscosity:    {concentration: true, wall: true, model: willems2020_nacl}
    mobility:     {concentration: true, wall: true, model: willems2020_nacl}
    diffusivity:  {concentration: true, wall: true, model: willems2020_nacl}
  driver: average
  parameters: willems2020_nacl
  temperature_K: 298.15
  concentration_M: 1
  species:
    - {z: 1, name: 'Na+'}
    - {z: -1, name: 'Cl-'}

inputs:
  mesh:
    groups: {reservoir: bulk, membrane: membrane, pore: pore}
    format: msh41
    path: clya.msh
"""
"""The reference case as a different hand would write it. Same run, different text."""


def test_ver09_round_trip_survives_reformatting_that_does_not_change_the_run() -> None:
    reference = loads_case(REFERENCE_CASE)
    other = loads_case(REFORMATTED_CASE)

    assert REFORMATTED_CASE != REFERENCE_CASE
    assert CaseArtefact(reference).hash == CaseArtefact(other).hash
    assert resolve(reference).provenance == resolve(other).provenance


def test_ver09_a_change_that_changes_the_run_changes_the_hash() -> None:
    reference = CaseArtefact(loads_case(REFERENCE_CASE)).hash
    for edit, replacement in (
        ("bias_V: 0.100", "bias_V: 0.200"),
        ("concentration_M: 1.0", "concentration_M: 0.15"),
        ("model: epnp-ns", "model: pnp-ns"),
        (
            "viscosity:    {model: willems2020_nacl, wall: true",
            "viscosity:    {model: none, wall: true",
        ),
        ("sources: wall", "sources: wall|membrane"),
    ):
        assert edit in REFERENCE_CASE
        altered = loads_case(REFERENCE_CASE.replace(edit, replacement))
        assert CaseArtefact(altered).hash != reference, edit


# PHY-21
def test_if03_a_misspelt_correction_model_is_refused_rather_than_silently_disabled() -> None:
    text = REFERENCE_CASE.replace(
        "viscosity:    {model: willems2020_nacl", "viscosity:    {model: willems2020_kcl"
    )
    with pytest.raises(CaseValidationError, match="willems2020_kcl"):
        loads_case(text)


def test_ver24_a_pqr_beside_a_model_without_a_fixed_charge_is_refused_naming_it() -> None:
    text = REFERENCE_CASE.replace(
        "inputs:\n", "inputs:\n  pqr: {path: x.pqr, format: pqr}\n", 1
    ).replace(
        "model: epnp-ns\n  flow: true\n  variable_density: true\n  inertia: true",
        "model: pb\n  flow: false\n  variable_density: false\n  inertia: false",
    )
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(text))
    message = str(raised.value)
    assert "'pb'" in message
    assert "inputs.pqr" in message
    assert "poisson" in message


@pytest.mark.parametrize(
    ("walls", "named"),
    [
        ("{ion_flux: no_flux, slip: free}", "slip: free"),
        ("{ion_flux: no_flux, slip: navier}", "slip: navier"),
        ("{ion_flux: prescribed, slip: no_slip}", "ion_flux: prescribed"),
    ],
)
def test_fr25_a_wall_condition_the_forms_do_not_pose_is_refused_not_recorded(
    walls: str, named: str
) -> None:
    text = REFERENCE_CASE.replace("walls: {ion_flux: no_flux, slip: no_slip}", f"walls: {walls}")
    with pytest.raises(UnsupportedCaseSection, match=named):
        resolve(loads_case(text))


# FR-16
def test_phy16_case_steric_diameters_are_checked_against_the_parameter_file() -> None:
    text = REFERENCE_CASE.replace("a_ion_nm: 0.50", "a_ion_nm: 0.66")
    with pytest.raises(CaseValidationError, match="a_ion_nm"):
        resolve(loads_case(text))


@pytest.mark.parametrize("key", ["a_ion_nm: 0.50", "a_water_nm: 0.311"])
def test_phy16_a_steric_diameter_that_is_not_a_number_is_refused_not_recorded(key: str) -> None:
    """No comparison with NaN is true, so the record held a NaN the solve never read."""
    name = key.split(":")[0]
    text = REFERENCE_CASE.replace(key, f"{name}: .nan", 1)
    assert text != REFERENCE_CASE
    with pytest.raises(CaseValidationError, match=name):
        resolve(loads_case(text))


def test_fr16_a_case_temperature_the_parameter_file_is_not_fitted_at_is_refused() -> None:
    text = REFERENCE_CASE.replace("temperature_K: 298.15", "temperature_K: 310.0")
    with pytest.raises(CaseValidationError, match=r"temperature_K is 310\.0 K.*298\.15 K"):
        resolve(loads_case(text))


WITH_POTASSIUM = REFERENCE_CASE.replace(
    "{name: Cl-, z: -1}]", "{name: Cl-, z: -1}, {name: K+, z: 1}]"
)


def test_fr35_a_species_the_correction_file_lacks_is_refused_not_an_uncaught_key_error() -> None:
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(WITH_POTASSIUM))
    assert str(raised.value) == (
        "electrolyte.species[2].name is 'K+', but the correction file 'willems2020_nacl' has no "
        "such species. It has Cl- and Na+. The case names this file in electrolyte.parameters, "
        "electrolyte.corrections.diffusivity.model and electrolyte.corrections.mobility.model. "
        "Use a species that the file has, or name a correction file that has 'K+'."
    )
    assert raised.value.case_paths == (
        "electrolyte.parameters",
        "electrolyte.corrections.diffusivity.model",
        "electrolyte.corrections.mobility.model",
        "electrolyte.species.2.name",
    )
    assert raised.value.exit_code == EXIT_CASE


def test_fr35_a_species_one_property_s_own_file_lacks_is_refused_naming_that_file(
    tmp_path: Path,
) -> None:
    """The reference file holds K+, so only the mobility's file is at fault."""
    shipped = correction_file("willems2020_nacl").read_text(encoding="utf-8")
    with_potassium = yaml.safe_load(shipped)
    with_potassium["species"]["K+"] = with_potassium["species"]["Na+"]
    (tmp_path / "kcl.yaml").write_text(yaml.safe_dump(with_potassium), encoding="utf-8")
    text = WITH_POTASSIUM.replace("parameters: willems2020_nacl", "parameters: kcl.yaml").replace(
        "diffusivity:  {model: willems2020_nacl", "diffusivity:  {model: kcl.yaml"
    )
    with pytest.raises(CaseValidationError, match="'willems2020_nacl' has no such species") as bad:
        resolve(loads_case(text), base=tmp_path)
    assert bad.value.case_paths == (
        "electrolyte.corrections.mobility.model",
        "electrolyte.species.2.name",
    )
    held = text.replace("mobility:     {model: willems2020_nacl", "mobility:     {model: kcl.yaml")
    names = [ion.name for ion in resolve(loads_case(held), base=tmp_path).electrolyte.species]
    assert names == ["Na+", "Cl-", "K+"]


def test_phy21_resolution_builds_the_named_model_s_configuration() -> None:
    resolved = resolve(loads_case(REFERENCE_CASE))
    assert resolved.model == "epnp-ns"
    assert resolved.electrolyte.parameter_file == "willems2020_nacl"
    assert resolved.electrolyte.switches.steric == "borukhov"
    assert resolved.model_options["order"] == 2
    assert resolved.model_options["pressure_order"] == 1
    assert resolved.newton.max_iterations == 100
    assert resolved.newton.relative_tolerance == pytest.approx(1e-6)
    assert resolved.stabilisation == "none"
    assert resolved.wall_distance_sources == "wall"


def test_phy21_a_classical_case_resolves_to_every_correction_off() -> None:
    text = REFERENCE_CASE.replace("model: willems2020_nacl", "model: none").replace(
        "steric:       {model: borukhov", "steric:       {model: none"
    )
    assert "parameters: willems2020_nacl" in text
    resolved = resolve(loads_case(text))
    switches = resolved.electrolyte.switches
    assert switches.steric == "none"
    assert {choice.model for choice in (switches.diffusivity, switches.mobility)} == {"none"}
    assert resolved.electrolyte.viscosity_0 > 0.0


# NUM-18
def test_phy24_an_electrostatic_model_has_no_transport_to_continue() -> None:
    corrections_block = (
        "  corrections:\n"
        "    diffusivity:  {model: willems2020_nacl, wall: true, concentration: true}\n"
        "    mobility:     {model: willems2020_nacl, wall: true, concentration: true}\n"
        "    viscosity:    {model: willems2020_nacl, wall: true, concentration: true}\n"
        "    permittivity: {model: willems2020_nacl}\n"
        "    density:      {model: willems2020_nacl}\n"
        "    steric:       {model: borukhov, a_ion_nm: 0.50, a_water_nm: 0.311}\n"
    )
    text = (
        REFERENCE_CASE.replace("model: epnp-ns", "model: pb")
        .replace(corrections_block, "")
        .replace("flow: true", "flow: false")
        .replace("variable_density: true", "variable_density: false")
        .replace("inertia: true", "inertia: false")
    )
    with pytest.raises(CaseValidationError, match="continuation") as raised:
        resolve(loads_case(text))
    assert "'pb'" in str(raised.value) and "none" in str(raised.value)


# NUM-18
@pytest.mark.parametrize(
    ("path", "was", "now"),
    [
        ("physics.flow", "flow: true", "flow: false"),
        ("physics.variable_density", "variable_density: true", "variable_density: false"),
        ("physics.inertia", "inertia: true", "inertia: false"),
        (
            "physics.dielectric_gradient_forces",
            "dielectric_gradient_forces: false",
            "dielectric_gradient_forces: true",
        ),
    ],
)
def test_fr25_a_switch_the_ladder_cannot_honour_is_refused_not_dropped(
    path: str, was: str, now: str
) -> None:
    text = REFERENCE_CASE.replace(was, now)
    assert now in text
    with pytest.raises(CaseValidationError, match=re.escape(path)) as raised:
        resolve(loads_case(text))
    assert "numerics.continuation: none" in str(raised.value)


# NUM-18, NUM-02
def test_num18_the_ladder_takes_two_switches_as_set_and_refuses_each_other() -> None:
    # A ladder that refused it would leave the logarithms without its start, and a refusal that
    # listed it among the switches held fixed would send the user to turn it off.
    text = REFERENCE_CASE.replace(" analyte_force,", "").replace(
        "stabilisation: none", "stabilisation: none\n  log_variables: true"
    )
    text = text.replace("inertia: true", "inertia: true\n  density_continuity: true")
    resolved = resolve(loads_case(text))
    assert resolved.continuation == "default_ladder"
    assert resolved.model_options["log_variables"] is True
    assert resolved.model_options["density_continuity"] is True
    with pytest.raises(CaseValidationError, match=r"physics\.inertia") as raised:
        resolve(loads_case(text.replace("inertia: true", "inertia: false")))
    assert "numerics.log_variables" not in str(raised.value)
    assert "physics.density_continuity" not in str(raised.value)
    taken = [record.name for record in SWITCHES if record.on_ladder]
    assert taken == ["density_continuity", "log_variables"]


def test_fr25_the_same_switch_on_a_single_rung_resolves_and_is_carried() -> None:
    text = REFERENCE_CASE.replace("inertia: true", "inertia: false").replace(
        "continuation: default_ladder", "continuation: none"
    )
    resolved = resolve(loads_case(text))
    assert resolved.model_options["inertia"] is False


def test_phy21_pnp_with_flow_is_refused_by_the_model_check_not_the_ladder_check() -> None:
    text = REFERENCE_CASE.replace("model: epnp-ns", "model: pnp")
    with pytest.raises(CaseValidationError, match=re.escape("physics.flow must be false")):
        resolve(loads_case(text))


def test_num03_the_reference_element_set_resolves_to_three_independent_orders() -> None:
    text = REFERENCE_CASE.replace(
        "elements: {phi: P2, c: P2, u: P2, p: P1}", "elements: {phi: P2, c: P2, u: P1, p: P1}"
    ).replace("stabilisation: none", "stabilisation: willems2020")
    resolved = resolve(loads_case(text))

    assert resolved.model_options["order"] == 2
    assert resolved.model_options["velocity_order"] == 1
    assert resolved.model_options["pressure_order"] == 1
    assert resolved.stabilisation == "willems2020"


def test_num03_an_equal_order_pair_is_refused_in_a_mode_that_supplies_no_flow_term() -> None:
    text = REFERENCE_CASE.replace(
        "elements: {phi: P2, c: P2, u: P2, p: P1}", "elements: {phi: P2, c: P2, u: P1, p: P1}"
    )
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(text))
    message = str(raised.value)
    assert "inf-sup" in message
    assert "numerics.elements.u" in message
    assert "willems2020" in message


def test_num03_phi_and_c_must_still_agree_and_the_message_names_both() -> None:
    text = REFERENCE_CASE.replace(
        "elements: {phi: P2, c: P2, u: P2, p: P1}", "elements: {phi: P2, c: P1, u: P2, p: P1}"
    )
    with pytest.raises(CaseValidationError) as raised:
        resolve(loads_case(text))
    message = str(raised.value)
    assert "numerics.elements.c" in message
    assert "numerics.elements.phi" in message


INF_SUP_UNSTABLE = REFERENCE_CASE.replace(
    "elements: {phi: P2, c: P2, u: P2, p: P1}", "elements: {phi: P2, c: P2, u: P1, p: P1}"
)


def test_num03_an_unstable_pair_is_refused_at_load_naming_inf_sup() -> None:
    with pytest.raises(CaseValidationError, match="inf-sup"):
        loads_case(INF_SUP_UNSTABLE)
    accepted = loads_case(
        INF_SUP_UNSTABLE.replace("stabilisation: none", "stabilisation: willems2020")
    )
    assert accepted.numerics.elements.u == "P1"


def test_phy21_the_resolved_declaration_and_boundaries_are_the_registry_s() -> None:
    from nanopnp.mesh.primitives import DEFAULT_BOUNDARIES
    from nanopnp.physics.registry import case_model, declaration

    resolved = resolve(loads_case(REFERENCE_CASE))
    assert resolved.declaration == declaration("epnp-ns")
    model = case_model(resolved)
    assert dict(resolved.essential_boundaries) == dict(
        model.essential_boundaries(DEFAULT_BOUNDARIES)
    )
    assert list(resolved.essential_boundaries) == list(
        model.essential_boundaries(DEFAULT_BOUNDARIES)
    )


def test_ver47_v010_validates_and_every_other_identifier_is_refused_with_what_to_edit() -> None:
    current = "nanopnp/case/v0.10"
    assert loads_case(REFERENCE_CASE).schema_id == current
    for other in ("v0.6", "v0.8", "v0.7", "v0.9", "v1"):
        declared = f"nanopnp/case/{other}"
        # An unknown key would be refused by the structure's check, which must come second.
        text = REFERENCE_CASE.replace(current, declared) + "\nunknown: 1\n"
        with pytest.raises(CaseValidationError) as refused:
            loads_case(text, source="old.yaml")
        said = str(refused.value)
        assert said.startswith("old.yaml: ") and declared in said and current in said
        assert "unknown" not in said
        assert (f"To open the file, declare {current!r}. The file is unchanged." in said) == (
            other in ("v0.6", "v0.8")
        )
