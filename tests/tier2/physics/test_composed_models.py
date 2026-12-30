"""VER-128: a model composed of terms by its case file, against results that hold exactly."""

from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import pytest
import yaml

from nanopnp import Case, Session
from nanopnp.core.errors import EXIT_OK
from nanopnp.core.hashing import decode_floats
from nanopnp.io.artefact import StageInputs
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.store import Store
from nanopnp.mesh.primitives import ELECTROLYTE_DOMAINS
from nanopnp.numerics.measures import AXISYMMETRIC
from nanopnp.physics.pb import debye_length_nm
from nanopnp.physics.registry import declaration
from nanopnp.pipeline.run import offered
from nanopnp.post.export import restored
from tests.tier2.mesh.test_installed_package import Installed, _run, installed, target_S
from tests.tier2.physics.test_wall_surface_charge import CONCENTRATION_M, _pore_case
from tests.tier2.post.test_access_conductance import TOLERANCE

if TYPE_CHECKING:
    from nanopnp.physics.interface import ModelSolution

__all__ = ["installed", "target_S"]

logger = logging.getLogger(__name__)

BIAS_V = 0.025
WALL_CHARGE_C_M2 = -0.01
RTOL = 1e-9
# Each solve stops with its undamped update below RTOL of every field, which bounds what is left
# of its error, so two solves of one problem differ by at most twice that.
AGREEMENT = 1e-8
# What the flow moves each of them by at the least, for the agreement above to mean anything.
SENSITIVITY = 1e-6

NO_FLOW = {"flow": False, "variable_density": False, "inertia": False}
ADDED_ALONE = "Extra migration alone"


def _without(model: str, name: str) -> list[str]:
    shown = [term.name for term in declaration(model).terms]
    assert name in shown
    return [each for each in shown if each != name]


@dataclass(frozen=True)
class Solved:
    solution: ModelSolution
    quantities: dict[str, Any]
    manifest: dict[str, Any]

    @property
    def terms(self) -> list[str]:
        return [each["name"] for each in self.manifest["solver"]["terms"]]

    @property
    def composed(self) -> list[str]:
        return [
            each["description"]
            for each in self.manifest["deviations"]["contributed"]
            if each["source"] == "physics.terms"
        ]


@pytest.fixture(scope="module")
def solved(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Solved]:
    work = tmp_path_factory.mktemp("composed")
    session = Session(Store(work / "store"), write=False)
    lam = debye_length_nm(CONCENTRATION_M)
    numerics = {
        "mesh": {"maxh_nm": 5.0, "wall_h_nm": lam / 5.0},
        "continuation": "none",
        "nonlinear": {"rtol": RTOL},
        # The default with the flow, stated so that the model without it solves for the same.
        "log_variables": True,
    }
    found: dict[str, Solved] = {}
    for name, given in {
        "pnp": {"model": "pnp", **NO_FLOW},
        "pnp-ns": {"model": "pnp-ns"},
        "no advection": {"model": "pnp-ns", "terms": _without("pnp-ns", "Advection")},
        "no body force": {"model": "pnp-ns", "terms": _without("pnp-ns", "Body force")},
    }.items():
        document = _pore_case(
            None,
            5.0 * lam,
            boundary_conditions={"bias_V": BIAS_V, "wall_charge_C_m2": WALL_CHARGE_C_M2},
            physics={"solid_permittivities": {"membrane": 1e-2}, **given},
            numerics=numerics,
            outputs=["current"] if name == "pnp" else ["current", "eof_rate"],
        )
        case = work / f"{name}.yaml"
        case.write_text(yaml.safe_dump(document), encoding="utf-8")
        result = session.run(Case.load(case))
        assert result.resolved is not None and result.manifest is not None
        inputs = StageInputs(
            resolved=result.resolved, upstream=offered("solve", result.artefacts, own=False)
        )
        solution, _ = restored(inputs, result.artefacts["solve"])
        found[name] = Solved(
            solution, dict(result.artefacts["qoi"].summary), dict(result.manifest.groups())
        )
    return found


def _difference(first: Solved, second: Solved, name: str) -> float:
    # The L2 distance over the fluid, relative to the first. The two cases mesh one geometry to
    # one stored mesh, so a field's values are in one order in both.
    import ngsolve as ngs

    one, other = first.solution.component(name), second.solution.component(name)
    assert len(one.vec) == len(other.vec)
    moved = ngs.GridFunction(one.space)
    moved.vec.data = one.vec
    moved.vec.FV().NumPy()[:] -= other.vec.FV().NumPy()
    mesh = first.solution.space.mesh
    fluid = mesh.Materials(ELECTROLYTE_DOMAINS)
    apart, whole = (
        AXISYMMETRIC.integrate(field * field, mesh, definedon=fluid) for field in (moved, one)
    )
    return math.sqrt(apart / whole)


def _apart(first: Solved, second: Solved) -> float:
    reference = first.quantities["current_A"]
    return abs(second.quantities["current_A"] - reference) / abs(reference)


def _all_apart(first: Solved, second: Solved) -> dict[str, float]:
    fields = [field.name for field in first.solution.model.fields]
    assert len(fields) == 3
    return {
        **{name: _difference(first, second, name) for name in fields},
        "current": _apart(first, second),
    }


@pytest.mark.ci
def test_ver128_the_flow_moves_the_ions_and_the_current_of_this_pore(
    solved: dict[str, Solved],
) -> None:
    # Without it, a list that the solve never applied would pass the tests below.
    moved = _all_apart(solved["pnp"], solved["pnp-ns"])
    logger.info("the flow moves: %s", moved)
    assert min(moved.values()) > SENSITIVITY


@pytest.mark.parametrize("left_out", ["Advection", "Body force"])
@pytest.mark.ci
def test_ver128_ions_that_no_flow_carries_are_those_of_the_model_without_flow(
    solved: dict[str, Solved], left_out: str
) -> None:
    apart = _all_apart(solved["pnp"], solved[f"no {left_out.lower()}"])
    logger.info("without %s: %s", left_out, apart)
    assert max(apart.values()) < AGREEMENT


@pytest.mark.ci
def test_ver128_without_the_body_force_there_is_no_flow(solved: dict[str, Solved]) -> None:
    driven = abs(solved["pnp-ns"].quantities["eof_m3_s"])
    assert driven > 0.0
    assert abs(solved["no body force"].quantities["eof_m3_s"]) < AGREEMENT * driven
    # The ions drive the flow still where they are not carried by it.
    assert abs(solved["no advection"].quantities["eof_m3_s"]) > 0.5 * driven


@pytest.mark.parametrize("left_out", ["Advection", "Body force"])
@pytest.mark.ci
def test_ver128_the_manifest_lists_the_terms_solved_and_names_the_one_left_out(
    solved: dict[str, Solved], left_out: str
) -> None:
    registered, composed = solved["pnp-ns"], solved[f"no {left_out.lower()}"]
    assert registered.composed == []
    assert [name for name in registered.terms if name != left_out] == composed.terms
    assert left_out in registered.terms
    (said,) = composed.composed
    assert f"leaves out {left_out}." in said


def test_ver128_a_packages_single_term_is_assembled_into_the_model_that_lists_it(
    installed: Installed, target_S: float
) -> None:
    terms = [*(term.name for term in declaration("pnp").terms), ADDED_ALONE]
    directory, result = _run(installed, "pnp", terms=terms)
    assert result.returncode == EXIT_OK, result.stderr
    record, manifest = (
        decode_floats(json.loads((directory / name).read_text(encoding="utf-8")))
        for name in (RUN_RECORD_FILENAME, MANIFEST_FILENAME)
    )
    measured = record["quantities"]["conductance_S"]
    error = abs(measured - target_S) / target_S
    logger.info("pnp with the term: %.6e S, %.3f %% from the target", measured, 100.0 * error)
    assert error < TOLERANCE, (
        f"G = {measured:.6e} S against {target_S:.6e} S, 1.5 times the Maxwell-Hall form: a term "
        "that the solve never assembles misses by 33 %"
    )
    (extension,) = manifest["inputs"]["extensions"]
    assert (extension["kind"], extension["name"]) == ("term", ADDED_ALONE)
    assert (extension["package"], extension["version"]) == ("nanopnp-fixture-ext", "1.2.3")
    assert len(bytes.fromhex(extension["digest"])) == 32
    added = manifest["solver"]["terms"][-1]
    assert (added["name"], added["verified_by"]) == (ADDED_ALONE, "VER-85")
    (deviation,) = manifest["deviations"]["contributed"]
    assert f"adds {ADDED_ALONE}." in deviation["description"]
