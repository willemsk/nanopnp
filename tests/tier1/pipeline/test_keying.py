"""Settings keyed only when set: left out of the case hash and the solve key at their default."""

from __future__ import annotations

from typing import Any

import pytest

from nanopnp import Case
from nanopnp.io.artefact import CaseArtefact
from nanopnp.io.case import CaseDocument
from nanopnp.io.keying import _CASE_HASH_KEEPS, key_parameters, unkeyed
from nanopnp.pipeline.case import resolve

FORM = {
    "name": "gaussian_ring",
    "quantity": "areal_charge_density",
    "parameters": {"centre_r_nm": 3.0, "centre_z_nm": 0.0, "width_nm": 0.5, "charge_e": -2.0},
    "origin_nm": [0.0, -3.0],
    "spacing_nm": [0.05, 0.05],
    "shape": [161, 121],
    "q_net_e": -2.0,
}

OFF_DEFAULT: dict[str, Any] = {
    "geometry.contour.spline": True,
    "numerics.mesh.sizes": {"protein_nm": 0.2},
    "numerics.log_variables": False,
    "physics.density_continuity": False,
    "physics.migration": False,
    "physics.terms": ["Poisson"],
    "electrolyte.trans_concentration_M": 0.5,
    "boundary_conditions.wall_charge_C_m2": -0.01,
    "inputs.charge.form": FORM,
    "inputs.charge.deposit": True,
}
"""A value off its default for every setting keyed only when set."""


def _base() -> Case:
    return Case.cylinder(concentration_M=1.0, bias_V=0.05, charge="rho.dx")


def _at(dump: dict[str, Any], path: str) -> tuple[dict[str, Any], str]:
    *blocks, leaf = path.split(".")
    for block in blocks:
        dump = dump[block]
    return dump, leaf


def _moved(document: CaseDocument, path: str) -> CaseDocument:
    dump = document.model_dump(by_alias=True)
    if path == "inputs.charge.form":
        # A form replaces the field document: a supplied charge names exactly one source.
        dump["inputs"]["charge"] = {"form": OFF_DEFAULT[path]}
    else:
        block, leaf = _at(dump, path)
        block[leaf] = OFF_DEFAULT[path]
    return CaseDocument.model_validate(dump)


def _holds(parameters: dict[str, Any], path: str) -> bool:
    block, leaf = _at(parameters, path)
    return leaf in block


def test_every_setting_keyed_when_set_is_listed_and_unkeyed_at_its_default() -> None:
    # A setting marked but missing here, or listed but unmarked, would go untested below.
    assert unkeyed(_base()) == set(OFF_DEFAULT)


@pytest.mark.parametrize("path", sorted(OFF_DEFAULT))
def test_a_setting_at_its_default_leaves_the_case_hash_as_it_was_before_the_setting(
    path: str,
) -> None:
    parameters = CaseArtefact(_base()).parameters
    assert _holds(parameters, path) == (path in _CASE_HASH_KEEPS)


@pytest.mark.parametrize("path", sorted(OFF_DEFAULT))
def test_a_setting_off_its_default_enters_the_case_hash(path: str) -> None:
    base = _base()
    moved = _moved(base, path)
    assert path not in unkeyed(moved)
    assert _holds(key_parameters(moved), path)
    assert CaseArtefact(moved).hash != CaseArtefact(base).hash


def test_the_case_hash_exception_stays_the_one_setting_keyed_before_the_rule() -> None:
    # Growing this set would key a later setting at its default and move stored case hashes.
    assert {"boundary_conditions.wall_charge_C_m2"} == _CASE_HASH_KEEPS
    assert unkeyed(_base()) >= _CASE_HASH_KEEPS


def test_the_solve_key_leaves_out_a_zero_wall_charge_and_one_salt() -> None:
    plain = Case.cylinder(concentration_M=1.0, bias_V=0.05)
    recorded = resolve(plain).solve_provenance
    assert "wall_charge_C_m2" not in recorded
    assert "trans_concentration_M" not in recorded
    assert recorded["model_options"]["log_variables"] is True
    assert recorded["model_options"]["density_continuity"] is True
    assert "migration" not in recorded["model_options"]

    charged = plain
    for path in (
        "boundary_conditions.wall_charge_C_m2",
        "physics.density_continuity",
        "physics.migration",
        "numerics.log_variables",
    ):
        charged = _moved(charged, path)
    salted = _moved(charged, "electrolyte.trans_concentration_M").model_dump(by_alias=True)
    # The ladder holds migration at its default; a single rung runs it as given.
    salted["numerics"]["continuation"] = "none"
    recorded = resolve(CaseDocument.model_validate(salted)).solve_provenance
    assert recorded["wall_charge_C_m2"] == OFF_DEFAULT["boundary_conditions.wall_charge_C_m2"]
    assert recorded["trans_concentration_M"] == OFF_DEFAULT["electrolyte.trans_concentration_M"]
    assert recorded["model_options"]["migration"] is False
    # Keyed where each is solved as true alone, so a case without it keeps its key.
    assert "log_variables" not in recorded["model_options"]
    assert "density_continuity" not in recorded["model_options"]


def test_an_absent_parent_block_leaves_nothing_out_and_keys_the_case() -> None:
    plain = Case.cylinder(concentration_M=1.0, bias_V=0.05)
    assert plain.inputs.charge is None
    assert "inputs.charge.form" not in unkeyed(plain)
    assert key_parameters(plain)["inputs"]["charge"] is None
