"""VER-133 (f): without migration no current flows, but for what another term drives."""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from nanopnp import Case, Session
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.hashing import decode_floats
from nanopnp.io.artefact import StageInputs
from nanopnp.io.case import CASE_SCHEMA
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.store import Store
from nanopnp.io.vocabulary import VELOCITY, concentration_field_name
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.registry import create, declaration
from nanopnp.pipeline.run import offered
from nanopnp.post.export import restored
from tests.tier2.mesh.test_installed_package import FACTOR, Installed, _run, installed, target_S
from tests.tier2.numerics.test_current_routes import PORE, SURFACE_CHARGE_C_M2
from tests.tier2.physics.test_composed_models import ADDED_ALONE
from tests.tier2.post.test_access_conductance import TOLERANCE

if TYPE_CHECKING:
    from nanopnp.physics.interface import ModelSolution
    from nanopnp.pipeline.run import RunResult

__all__ = ["installed", "target_S"]

logger = logging.getLogger(__name__)

CONCENTRATION_M = 0.15
BIAS_V = 0.15
# numerics.nonlinear.rtol, at its default: each field's last update is below it, relative.
RTOL = 1e-6

NO_FLOW = {"flow": False, "variable_density": False, "inertia": False}


def _document(name: str, physics: dict[str, object], **electrolyte: object) -> dict[str, object]:
    drifts = physics.get("migration", True)
    return {
        "schema": CASE_SCHEMA,
        "name": name,
        "geometry": {
            "pore": {"shape": "cylinder", "radius_nm": PORE.pore_radius_nm},
            "membrane": {"thickness_nm": PORE.membrane_thickness_nm},
            "reservoir": {"radius_nm": PORE.reservoir_radius_nm},
        },
        "electrolyte": {
            "species": [{"name": "Na+", "z": 1}, {"name": "Cl-", "z": -1}],
            "concentration_M": CONCENTRATION_M,
            "parameters": "willems2020_nacl",
            "corrections": {
                **{
                    each: {"model": "willems2020_nacl"}
                    for each in ("diffusivity", "mobility", "viscosity", "permittivity", "density")
                },
                "steric": {"model": "borukhov"},
            },
            **electrolyte,
        },
        "boundary_conditions": {"bias_V": BIAS_V, "wall_charge_C_m2": SURFACE_CHARGE_C_M2},
        "physics": {
            "model": "epnp-ns",
            "solid_permittivities": {"membrane": 2.0},
            **physics,
        },
        "numerics": {
            "mesh": {"maxh_nm": 5.0, "wall_h_nm": 0.4},
            "continuation": "default_ladder" if drifts else "none",
            # No ion screens the wall's charge, whose potential is about 70 thermal voltages here,
            # and one Newton step moves the potential by one at most.
            "nonlinear": {"max_iter": 100 if drifts else 300},
        },
        "outputs": ["current", "transport_numbers"],
    }


@dataclass(frozen=True)
class Solved:
    result: RunResult
    solution: ModelSolution

    @property
    def quantities(self) -> dict[str, Any]:
        return dict(self.result.artefacts["qoi"].summary)


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Solved]:
    work = tmp_path_factory.mktemp("without-migration")
    session = Session(Store(work / "store"), write=False)
    found: dict[str, Solved] = {}
    for name, document in {
        "with": _document("with", {}),
        "flow": _document("flow", {"migration": False}),
        "no flow": _document("no-flow", {"migration": False, **NO_FLOW}),
        "unequal": _document("unequal", {"migration": False}, trans_concentration_M=0.3),
    }.items():
        case = work / f"{name}.yaml"
        case.write_text(yaml.safe_dump(document), encoding="utf-8")
        result = session.run(Case.load(case))
        assert result.resolved is not None
        inputs = StageInputs(
            resolved=result.resolved, upstream=offered("solve", result.artefacts, own=False)
        )
        found[name] = Solved(result, restored(inputs, result.artefacts["solve"])[0])
    return found


@pytest.mark.ci
@pytest.mark.parametrize("name", ["flow", "no flow"])
def test_ver133_without_migration_each_ion_stays_at_its_bulk_and_no_current_flows(
    solved: dict[str, Solved], name: str
) -> None:
    import ngsolve as ngs

    run = solved[name]
    solution = run.solution
    mesh = solution.space.mesh
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)

    def norm(field: object) -> float:
        return math.sqrt(AXISYMMETRIC.integrate(field, mesh, definedon=fluid))

    whole = norm(ngs.CF(1.0))
    for species in solution.model.species:
        concentration = solution.component(concentration_field_name(species))
        departure = norm((concentration - 1.0) ** 2) / whole
        logger.info("%s, %s: %.2e of the bulk", name, species, departure)
        assert departure <= RTOL
    if name == "flow":
        velocity = solution.component(VELOCITY)
        reference = solved["with"].solution.component(VELOCITY)
        moving = math.sqrt(
            AXISYMMETRIC.integrate(
                ngs.InnerProduct(reference, reference),
                solved["with"].solution.space.mesh,
                definedon=solved["with"].solution.space.mesh.Materials(ELECTROLYTE_DOMAINS),
            )
        )
        assert norm(ngs.InnerProduct(velocity, velocity)) <= RTOL * moving

    found, reference_A = run.quantities, abs(solved["with"].quantities["current_A"])
    assert reference_A > 0.0
    assert max(abs(value) for value in found["currents_A"].values()) <= RTOL * reference_A
    assert found["routes_checked"] is False
    assert found["conductance_S"] is None
    assert found["transport_number"] is None
    assert run.result.section_currents().equilibrium


@pytest.mark.ci
def test_ver133_between_unequal_reservoirs_the_routes_are_still_checked(
    solved: dict[str, Solved],
) -> None:
    found = solved["unequal"].quantities
    assert found["routes_checked"] is True
    assert found["route_agreement"]["scale_A"] > 0.0
    assert not solved["unequal"].result.section_currents().equilibrium


def test_ver133_a_registered_drift_alone_still_drives_a_current_that_is_checked(
    installed: Installed, target_S: float
) -> None:
    terms = [*(term.name for term in declaration("pnp").terms), ADDED_ALONE]
    directory, result = _run(installed, "pnp", label="-drift", terms=terms, migration=False)
    assert result.returncode == EXIT_OK, result.stderr
    record = decode_floats(json.loads((Path(directory) / RUN_RECORD_FILENAME).read_text("utf-8")))
    found = record["quantities"]
    assert found["routes_checked"] is True
    # The term's drift is half of migration's, which target_S holds FACTOR = 1.5 times.
    half_S = target_S / FACTOR / 2.0
    error = abs(found["conductance_S"] - half_S) / half_S
    logger.info("the registered drift alone: %.3f %% from half the closed form", 100.0 * error)
    assert error < TOLERANCE


def test_ver133_the_dielectric_pair_counts_as_driving_and_the_other_terms_do_not() -> None:
    def undriven(**options: bool) -> bool:
        return bool(create("epnp-ns", concentration_M=0.1, **options).undriven)  # type: ignore[attr-defined]

    assert undriven(migration=False)
    assert undriven(migration=False, density_continuity=True)
    assert not undriven(migration=False, dielectric_gradient_forces=True)
    assert not undriven()
