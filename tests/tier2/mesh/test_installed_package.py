"""VER-85, VER-94: a term, a pore shape, a charge form and a stage from an installed package."""

from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from nanopnp.core.errors import EXIT_CASE, EXIT_GATE, EXIT_OK
from nanopnp.core.hashing import decode_floats
from nanopnp.io.manifest import MANIFEST_FILENAME, UNVERIFIED
from nanopnp.io.runs import RUN_RECORD_FILENAME
from nanopnp.io.store import Store
from nanopnp.materials.electrolyte import Electrolyte
from nanopnp.physics import registry
from tests.tier2.post.test_access_conductance import (
    BIAS_V,
    CONCENTRATION_M,
    MEMBRANE_THICKNESS_NM,
    PORE_RADIUS_NM,
    TOLERANCE,
    bulk_conductivity_S_m,
    maxwell_hall_conductance_S,
)

logger = logging.getLogger(__name__)

RESERVOIR_RADIUS_NM = 50.0

# The added term's drift is half the migration drift, so it scales each ion's migration flux, and
# an uncharged pore's conductance at uniform concentration, by 1.5 (SPECIFICATION.md section 7.3,
# NOTE on VER-85).
FACTOR = 1.5

ADDED_TERM = "Extra migration"

CASE = """
schema: nanopnp/case/v0.10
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
  model: {model}{terms}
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
    registrar.written_for(0)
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
    installed: Installed,
    model: str,
    folder: Path | None = None,
    label: str = "",
    terms: Sequence[str] = (),
    migration: bool = True,
) -> tuple[Path, subprocess.CompletedProcess[str]]:
    case = installed.work / f"{model}{label}.case.yaml"
    # JSON is YAML, so a name with any character is written whole.
    listed = f"\n  terms: {json.dumps(list(terms))}" if terms else ""
    case.write_text(
        CASE.format(
            model=model,
            terms=listed if migration else f"{listed}\n  migration: false",
            mesh=installed.mesh,
            concentration_M=CONCENTRATION_M,
            bias_V=BIAS_V,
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
        ("term", "Extra migration alone", []),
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


DOORS_PACKAGE = "nanopnp-fixture-doors"
DOORS_VERSION = "2.0.0"
DOORS_NEXT_VERSION = "2.0.1"

TRANS_RADIUS_NM = 2.0
CIS_RADIUS_NM = 3.0

# VER-94: VER-85's case on a cone the package draws, with no mesh supplied.
CONE_CASE = """
schema: nanopnp/case/v0.10
name: {shape}
geometry:
  pore: {{shape: {shape}, trans_radius_nm: {trans}, cis_radius_nm: {cis}}}
  membrane: {{thickness_nm: {thickness}}}
  reservoir: {{radius_nm: {reservoir}}}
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
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{membrane: 2.0}}
numerics:
  continuation: none
  mesh: {{maxh_nm: 4.1667, wall_h_nm: 0.5}}
outputs: [current]
"""

RING_CHARGE_E = -2.0

RING_CASE = """
schema: nanopnp/case/v0.10
name: fixture-ring
inputs:
  charge:
    form:
      name: fixture-ring
      quantity: areal_charge_density
      parameters: {{centre_r_nm: 6, centre_z_nm: 0, width_nm: 1, charge_e: {charge}}}
      origin_nm: [0, -6]
      spacing_nm: [0.1, 0.1]
      shape: [121, 121]
      q_net_e: {charge}
geometry:
  pore: {{shape: cylinder, radius_nm: 2.0}}
  membrane: {{thickness_nm: {thickness}}}
  reservoir: {{radius_nm: 20.0}}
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
  model: pnp
  flow: false
  variable_density: false
  inertia: false
  solid_permittivities: {{membrane: 2.0}}
numerics:
  continuation: none
  mesh: {{maxh_nm: 1.0, wall_h_nm: 0.5}}
"""


@dataclass(frozen=True)
class Doors:
    folder: Path
    next_folder: Path
    work: Path

    @property
    def store(self) -> Path:
        return self.work / "store"

    def run(
        self, name: str, text: str, *arguments: str, label: str = ""
    ) -> tuple[Run, subprocess.CompletedProcess[str]]:
        case = self.work / f"{name}.case.yaml"
        case.write_text(text, encoding="utf-8")
        directory = self.work / "runs" / f"{name}{label}"
        result = _cli(
            "run",
            str(case),
            "--store",
            str(self.store),
            "--run-dir",
            str(directory),
            *arguments,
            path=self.folder,
        )
        assert result.returncode == EXIT_OK, result.stderr
        found = Run(
            decode_floats(json.loads((directory / RUN_RECORD_FILENAME).read_text("utf-8"))),
            decode_floats(json.loads((directory / MANIFEST_FILENAME).read_text("utf-8"))),
        )
        return found, result


def _cone_case(shape: str) -> str:
    return CONE_CASE.format(
        shape=shape,
        trans=TRANS_RADIUS_NM,
        cis=CIS_RADIUS_NM,
        thickness=MEMBRANE_THICKNESS_NM,
        reservoir=RESERVOIR_RADIUS_NM,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
    )


@pytest.fixture(scope="module")
def doors(
    tmp_path_factory: pytest.TempPathFactory, doors_distribution: Callable[..., Path]
) -> Doors:
    work = tmp_path_factory.mktemp("doors")
    return Doors(
        doors_distribution(work / "site"),
        doors_distribution(work / "site-next", DOORS_NEXT_VERSION),
        work,
    )


@pytest.fixture(scope="module")
def cones(doors: Doors) -> dict[str, Run]:
    return {
        shape: doors.run(shape, _cone_case(shape))[0]
        for shape in ("fixture-cone", "fixture-drawn-cone")
    }


@pytest.fixture(scope="module")
def cone_target_S() -> float:
    conductivity = bulk_conductivity_S_m(Electrolyte.from_parameter_file(), CONCENTRATION_M)
    a, b, h = (each * 1e-9 for each in (TRANS_RADIUS_NM, CIS_RADIUS_NM, MEMBRANE_THICKNESS_NM))
    return conductivity / (h / (math.pi * a * b) + 1.0 / (4.0 * a) + 1.0 / (4.0 * b))


def _named(manifest: dict[str, Any]) -> list[tuple[str, str, str, str]]:
    return [
        (each["package"], each["version"], each["kind"], each["name"])
        for each in manifest["inputs"]["extensions"]
    ]


def _artefact(doors: Doors, run: Run, stage: str) -> dict[str, Any]:
    entry = run.record["artefacts"][stage]
    artefact = Store(doors.store).get(entry["schema"], entry["hash"])
    assert artefact is not None, stage
    return dict(artefact.summary)


@pytest.mark.parametrize("shape", ["fixture-cone", "fixture-drawn-cone"])
def test_ver94_an_installed_cone_meets_the_cones_closed_form(
    cones: dict[str, Run], cone_target_S: float, shape: str
) -> None:
    measured = cones[shape].record["quantities"]["conductance_S"]
    error = abs(measured - cone_target_S) / cone_target_S
    logger.info(
        "%s: G = %.6e S against the cone's %.6e S, %.3f %%",
        shape,
        measured,
        cone_target_S,
        100.0 * error,
    )
    assert error < TOLERANCE, (
        f"{shape}: G = {measured:.6e} S against the cone's {cone_target_S:.6e} S, "
        f"{100.0 * error:.2f} %; a cylinder the region drew in its place misses by 30 %"
    )
    assert (DOORS_PACKAGE, DOORS_VERSION, "pore_shape", shape) in _named(cones[shape].manifest)


def test_ver94_a_drawn_cone_holds_the_outline_cones_areas(
    doors: Doors, cones: dict[str, Run]
) -> None:
    outlined, drawn = (
        _artefact(doors, cones[shape], "region")["face_areas_nm2"]
        for shape in ("fixture-cone", "fixture-drawn-cone")
    )
    for face in ("electrolyte", "membrane"):
        assert drawn[face] == pytest.approx(outlined[face], rel=1e-9), face


def test_ver94_env_lists_every_registration_through_the_doors(doors: Doors) -> None:
    result = _cli("env", "--json", path=doors.folder)
    assert result.returncode == EXIT_OK, result.stderr
    (package,) = json.loads(result.stdout)["extensions"]
    assert (package["package"], package["version"]) == (DOORS_PACKAGE, DOORS_VERSION)
    assert sorted((each["kind"], each["name"]) for each in package["registrations"]) == [
        ("charge_form", "fixture-ring"),
        ("pore_shape", "fixture-cone"),
        ("pore_shape", "fixture-drawn-cone"),
        ("stage", "resistance"),
    ]


def test_ver94_a_charge_form_written_in_the_case_conserves_its_charge(doors: Doors) -> None:
    from nanopnp.charge.fields import CONSERVATION_TOL

    text = RING_CASE.format(
        charge=RING_CHARGE_E,
        thickness=MEMBRANE_THICKNESS_NM,
        concentration_M=CONCENTRATION_M,
        bias_V=BIAS_V,
    )
    run, _ = doors.run("fixture-ring", text, "--upto", "charge")
    q_mesh_e = run.manifest["charge"]["charge"]["conservation"]["q_mesh_e"]
    error = abs(q_mesh_e - RING_CHARGE_E) / abs(RING_CHARGE_E)
    logger.info(
        "fixture-ring: q_mesh = %.6f e against %.1f e, %.2e", q_mesh_e, RING_CHARGE_E, error
    )
    assert error < CONSERVATION_TOL, (
        f"the ring deposits {q_mesh_e:.6f} e of {RING_CHARGE_E} e: {error:.2e}"
    )
    assert _named(run.manifest) == [(DOORS_PACKAGE, DOORS_VERSION, "charge_form", "fixture-ring")]


def test_ver94_an_installed_stage_is_walked_last_and_read_stored_again(
    doors: Doors, cones: dict[str, Run]
) -> None:
    run = cones["fixture-cone"]
    assert run.record["stages"][-1]["stage"] == "resistance"
    assert not run.record["stages"][-1]["cached"]
    stored = _artefact(doors, run, "resistance")["resistance_ohm"]
    conductance_S = run.record["quantities"]["conductance_S"]
    assert stored == pytest.approx(1.0 / conductance_S, rel=1e-12)
    assert (DOORS_PACKAGE, DOORS_VERSION, "stage", "resistance") in _named(run.manifest)

    again, _ = doors.run("fixture-cone", _cone_case("fixture-cone"), label="-again")
    (last,) = (each for each in again.record["stages"] if each["stage"] == "resistance")
    assert last["cached"]
    assert last["hash"] == run.record["artefacts"]["resistance"]["hash"]


def test_ver94_a_reproduction_reports_another_version_and_refuses_an_absent_one(
    doors: Doors, cones: dict[str, Run]
) -> None:
    directory = str(doors.work / "runs" / "fixture-cone")
    moved = ("extensions.pore_shape.fixture-cone", "extensions.stage.resistance")

    reported = _cli("reproduce", directory, "--json", path=doors.next_folder)
    assert reported.returncode == EXIT_OK, reported.stdout + reported.stderr
    environment = json.loads(reported.stdout)["environment"]
    assert sorted(each["key"] for each in environment if each["key"].startswith("extensions.")) == [
        *moved
    ]

    strict = _cli("reproduce", directory, "--strict-environment", path=doors.next_folder)
    assert strict.returncode == EXIT_GATE, strict.stderr
    for key in moved:
        assert key in strict.stderr

    absent = _cli("reproduce", directory, path=doors.work / "site-absent")
    assert absent.returncode == EXIT_GATE, absent.stderr
    assert f"{DOORS_PACKAGE} {DOORS_VERSION}" in absent.stderr
    assert "not installed" in absent.stderr
