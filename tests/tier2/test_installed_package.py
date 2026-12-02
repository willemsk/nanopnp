"""VER-85 (FR-40, QR-14): a term from an installed package, found by a fresh process, is solved."""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from test_access_conductance import (
    BIAS_V,
    CONCENTRATION_M,
    MEMBRANE_THICKNESS_NM,
    PORE_RADIUS_NM,
    TOLERANCE,
    bulk_conductivity_S_m,
    maxwell_hall_conductance_S,
)

from nanopnp.core.errors import EXIT_CASE, EXIT_OK
from nanopnp.core.hashing import decode_floats
from nanopnp.io.manifest import MANIFEST_FILENAME, UNVERIFIED
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.physics import registry

logger = logging.getLogger(__name__)

RESERVOIR_RADIUS_NM = 50.0

# The added term's drift is half the migration drift, so it scales each ion's migration flux, and
# an uncharged pore's conductance at uniform concentration, by 1.5 (SPECIFICATION.md section 7.3,
# NOTE on VER-85).
FACTOR = 1.5

ADDED_TERM = "Extra migration"

CASE = """
schema: nanopnp/case/v0.8
name: {model}
inputs:
  mesh: {{path: {mesh}, format: msh41, groups: {{default: interface}}}}
electrolyte:
  species: [{{name: Na+, z: +1}}, {{name: Cl-, z: -1}}]
  concentration_M: {concentration_M}
  parameters: willems2020_nacl
  corrections:
    diffusivity: {{model: none}}
    mobility: {{model: none}}
    permittivity: {{model: none}}
    steric: {{model: none}}
boundary_conditions: {{bias_V: {bias_V}, ground: cis}}
physics:
  model: {model}
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{membrane: 2.0}}
numerics: {{continuation: none}}
outputs: [current]
"""

RAISING_PACKAGE = "nanopnp-broken-ext"
RAISING_VERSION = "0.0.9"
RAISING_SOURCE = """
def register(registrar):
    registrar.written_for(1)
    raise RuntimeError("the broken extension's own failure")
"""


def _cli(*arguments: str, path: Path) -> subprocess.CompletedProcess[str]:
    environment = dict(os.environ, PYTHONPATH=str(path))
    command = "import sys; from nanopnp.cli import main; sys.exit(main())"
    return subprocess.run(
        [sys.executable, "-c", command, *arguments],
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


@dataclass(frozen=True)
class Installed:
    folder: Path
    mesh: Path
    work: Path


@dataclass(frozen=True)
class Run:
    record: dict[str, Any]
    manifest: dict[str, Any]


@pytest.fixture(scope="module")
def installed(
    tmp_path_factory: pytest.TempPathFactory, extension_distribution: Callable[..., Path]
) -> Installed:
    from nanopnp.geometry.pore import CylinderPore
    from nanopnp.mesh.adapter import from_ngsolve, write_msh41
    from nanopnp.mesh.primitives import mesh_cylinder_pore

    work = tmp_path_factory.mktemp("installed")
    folder = extension_distribution(work / "site")
    pore = CylinderPore(PORE_RADIUS_NM, MEMBRANE_THICKNESS_NM, RESERVOIR_RADIUS_NM)
    mesh = mesh_cylinder_pore(pore, maxh_nm=RESERVOIR_RADIUS_NM / 12.0, wall_h_nm=0.5)
    return Installed(folder, write_msh41(from_ngsolve(mesh), work / "pore.msh"), work)


def _run(
    installed: Installed, model: str, folder: Path | None = None, label: str = ""
) -> tuple[Path, subprocess.CompletedProcess[str]]:
    case = installed.work / f"{model}.case.yaml"
    case.write_text(
        CASE.format(
            model=model, mesh=installed.mesh, concentration_M=CONCENTRATION_M, bias_V=BIAS_V
        ),
        encoding="utf-8",
    )
    directory = installed.work / "runs" / f"{model}{label}"
    arguments = ("run", str(case), "--store", str(installed.work / "store"))
    result = _cli(*arguments, "--run-dir", str(directory), path=folder or installed.folder)
    return directory, result


@pytest.fixture(scope="module")
def runs(installed: Installed) -> dict[str, Run]:
    found: dict[str, Run] = {}
    for model in ("fixture-pnp", "fixture-pnp-unverified"):
        directory, result = _run(installed, model)
        assert result.returncode == EXIT_OK, result.stderr
        found[model] = Run(
            decode_floats(json.loads((directory / RUN_RECORD_FILENAME).read_text("utf-8"))),
            decode_floats(json.loads((directory / MANIFEST_FILENAME).read_text("utf-8"))),
        )
    return found


@pytest.fixture(scope="module")
def target_S() -> float:
    conductivity = bulk_conductivity_S_m(Electrolyte.from_parameter_file(), CONCENTRATION_M)
    analytic = maxwell_hall_conductance_S(
        conductivity, radius_nm=PORE_RADIUS_NM, length_nm=MEMBRANE_THICKNESS_NM
    )
    return FACTOR * analytic


# QR-01
def test_ver85_an_installed_term_is_assembled_into_the_solve(
    runs: dict[str, Run], target_S: float
) -> None:
    measured = runs["fixture-pnp"].record["quantities"]["conductance_S"]
    error = abs(measured - target_S) / target_S
    logger.info(
        "fixture-pnp: G = %.6e S against 1.5 x Maxwell-Hall %.6e S, %.3f %%",
        measured,
        target_S,
        100.0 * error,
    )
    assert error < TOLERANCE, (
        f"G = {measured:.6e} S against {target_S:.6e} S, 1.5 times the Maxwell-Hall form: "
        f"{100.0 * error:.2f} %; a term the solve never assembles misses by 33 %"
    )


def test_ver85_the_manifest_names_the_package_and_each_term_s_case(
    runs: dict[str, Run],
) -> None:
    pnp = {term.name: term.verified_by for term in registry.declaration("pnp").kernel_terms}
    for model, case in (("fixture-pnp", "VER-85"), ("fixture-pnp-unverified", UNVERIFIED)):
        manifest = runs[model].manifest
        (extension,) = manifest["inputs"]["extensions"]
        assert extension["package"] == "nanopnp-fixture-ext"
        assert extension["version"] == "1.2.3"
        assert (extension["kind"], extension["name"]) == ("model", model)
        assert len(extension["digest"]) == 64
        int(extension["digest"], 16)

        *shipped, added = manifest["solver"]["terms"]
        assert (added["name"], added["clause"], added["verified_by"]) == (
            ADDED_TERM,
            "PHY-04",
            case,
        )
        assert "Nernst\N{EN DASH}Planck" in {term["name"] for term in shipped}
        for term in shipped:
            assert term["verified_by"] == pnp[term["name"]], term


def test_ver85_env_lists_the_installed_registrations(installed: Installed) -> None:
    result = _cli("env", "--json", path=installed.folder)
    assert result.returncode == EXIT_OK, result.stderr
    (package,) = json.loads(result.stdout)["extensions"]
    assert (package["package"], package["version"]) == ("nanopnp-fixture-ext", "1.2.3")
    assert sorted(
        (each["kind"], each["name"], each["unverified"]) for each in package["registrations"]
    ) == [
        ("model", "fixture-pnp", []),
        ("model", "fixture-pnp-unverified", [ADDED_TERM]),
    ]


def test_ver85_a_package_that_raises_stops_run_and_env_by_name(
    installed: Installed, extension_distribution: Callable[..., Path]
) -> None:
    folder = installed.work / "site-broken"
    extension_distribution(folder)
    extension_distribution(
        folder, package=RAISING_PACKAGE, version=RAISING_VERSION, source=RAISING_SOURCE
    )
    directory, run = _run(installed, "fixture-pnp", folder, "-refused")
    env = _cli("env", path=folder)
    for result in (run, env):
        assert result.returncode == EXIT_CASE, result.stderr
        assert f"extension {RAISING_PACKAGE} {RAISING_VERSION}" in result.stderr
        assert "the broken extension's own failure" in result.stderr
    assert not directory.exists()
