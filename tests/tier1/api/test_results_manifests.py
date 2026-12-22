"""What two runs' manifests differ in (VER-121)."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp import Case, Project
from nanopnp.api.results import RunData, manifest_differences
from nanopnp.core.errors import MissingFileError
from nanopnp.core.threads import PINNING_VARIABLES
from nanopnp.io.manifest import MANIFEST_FILENAME
from nanopnp.validation.charged_tube import write_charged_tube

TUBE = "charged-tube"
BIAS = "boundary_conditions.bias_V"

# By hand: the two runs differ in their bias and their threads, so in the keys of the stages that
# read the bias, in what the solve measured of its potential, and in the times it took.
APART = {
    "inputs.case",
    *(f"inputs.artefacts.{name}.hash" for name in ("case", "solve", "qoi", "report")),
    "inputs.overrides",
    f"inputs.overrides.{BIAS}.model",
    f"inputs.overrides.{BIAS}.study",
    *(f"solver.run.field_norms.potential.{norm}" for norm in ("gradient", "integral", "l2")),
    "solver.run.rungs",
    "solver.run.seconds",
    "solver.run.threads",
}


def test_ver121_b_two_manifests_differ_at_exactly_the_paths_their_runs_do(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The case alone does not say that two runs solved on other threads; a path left out, or one
    # listed that both share, names the wrong cause of the difference between them.
    project = Project.create(tmp_path / "project")
    project.import_case(Case.load(write_charged_tube(tmp_path / "tube")))
    project.models.choose_physics(TUBE, "poisson")
    project.studies.set_value(TUBE, "numerics.continuation", "none")
    project.studies.set_value(TUBE, "outputs", ["fields"])
    case = project.studies.case(TUBE)
    runs = []
    for threads, bias in (("1", 0.05), ("2", 0.1)):
        for variable in PINNING_VARIABLES:
            monkeypatch.setenv(variable, threads)
        runs.append(RunData.open(project.session().run(case.with_({BIAS: bias})).directory))
    one, two = runs
    found = manifest_differences(one, two)
    assert [path for path, _, _ in found] == sorted(APART)
    held = {path: values for path, *values in found}
    assert held["solver.run.threads"] == [1, 2]
    assert held["inputs.case"] == [one.record.case, two.record.case]
    # The project's model holds 0.05 V, which the first run therefore does not override.
    assert held[f"inputs.overrides.{BIAS}.study"] == [None, 0.1]
    assert manifest_differences(two, one) == tuple((path, b, a) for path, a, b in found)
    assert manifest_differences(one, one) == ()
    (two.directory / MANIFEST_FILENAME).unlink()
    with pytest.raises(MissingFileError, match="manifest"):
        manifest_differences(one, two)
