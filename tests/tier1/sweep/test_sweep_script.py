"""VER-123 (h): the scripts that run a sweep on a cluster."""

from __future__ import annotations

import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.sweep.cluster import ARRAY_SIZE, shell, slurm
from nanopnp.sweep.plan import SweepPlan, plan_from_document
from nanopnp.sweep.run import THREAD_VARIABLES
from tests.tier1.sweep.test_sweep_plan import BASE

SWEEP = """
schema: nanopnp/sweep/v0.5
name: grid
base: base.yaml
axes:
  - {name: bias, path: boundary_conditions.bias_V, origin: 1, values: [-0.05, 0.05, 0.1]}
  - {name: salt, sample: {method: latin_hypercube, count: 5, seed: 1,
     ranges: {electrolyte.concentration_M: {min: 0.1, max: 1.0}}}}
"""
WAVED = """
schema: nanopnp/sweep/v0.5
name: chain
base: base.yaml
axes:
  - {name: bias, path: boundary_conditions.bias_V, values: [0.0, 0.05, 0.1]}
"""


@pytest.fixture
def plan(tmp_path: Path) -> SweepPlan:
    return _planned(tmp_path, SWEEP)


def _planned(folder: Path, text: str) -> SweepPlan:
    base = BASE.format(mesh=folder / "pore.vol", outputs="[current]")
    (folder / "base.yaml").write_text(base, encoding="utf-8")
    source = folder / "a.sweep.yaml"
    source.write_text(text, encoding="utf-8")
    return plan_from_document(source, check_meshes=False)


def _submission(plan: SweepPlan, folder: Path, **options: object) -> tuple[str, str, str]:
    files = slurm(
        plan,
        folder / "plan.json",
        store=folder / "store",
        workdir=folder,
        out=folder / "submit.sh",
        **options,  # type: ignore[arg-type]
    )
    assert [path.name for path in files] == [
        "submit.sh",
        "submit.member.sbatch",
        "submit.collect.sbatch",
    ]
    submit, member, collector = files.values()
    return submit, member, collector


def _arrays(submit: str) -> list[tuple[str, int]]:
    found = re.findall(r"--array=(\S+) --export=ALL,WAVE_FIRST=(\d+)", submit)
    return [(span, int(first)) for span, first in found]


def _command(script: str, action: str) -> list[str]:
    line = next(line for line in script.splitlines() if f"nanopnp sweep {action} " in line)
    return shlex.split(line.removeprefix("exec "))


# -- slurm --------------------------------------------------------------------


def test_ver123_each_wave_is_an_array_counted_from_zero_after_the_one_before(
    tmp_path: Path,
) -> None:
    plan = _planned(tmp_path, WAVED)
    submit, member, collector = _submission(plan, tmp_path, concurrency=7)
    assert len(plan.waves()) == 3
    assert _arrays(submit) == [(f"0-{last - first - 1}%7", first) for first, last in plan.waves()]
    sent = [line for line in submit.splitlines() if line.startswith("previous=$(sbatch")]
    assert len(sent) == 4
    assert all("--dependency=afterany:$previous" in line for line in sent)
    assert [shlex.split(line.rstrip(")"))[-1] for line in sent] == [
        *[str(tmp_path / "submit.member.sbatch")] * 3,
        str(tmp_path / "submit.collect.sbatch"),
    ]
    plan_file, store = str(tmp_path / "plan.json"), str(tmp_path / "store")
    assert _command(member, "run") == [
        *("nanopnp", "sweep", "run", plan_file, "--store", store),
        *("--index", "$((WAVE_FIRST + SLURM_ARRAY_TASK_ID))"),
    ]
    assert _command(collector, "collect") == [
        *("nanopnp", "sweep", "collect", plan_file, "--store", store, "--csv"),
    ]


def test_ver123_a_wave_over_the_array_size_is_cut_into_arrays_that_cover_it_once(
    plan: SweepPlan, tmp_path: Path
) -> None:
    assert plan.waves() == ((0, 5), (5, 15))
    submit, _, _ = _submission(plan, tmp_path, array_size=2)
    assert _arrays(submit) == [
        ("0-1%64", 0),
        ("0-1%64", 2),
        ("0-0%64", 4),
        *(("0-1%64", first) for first in range(5, 15, 2)),
    ]
    # Slurm's own default refuses a task index of 1001 and above.
    assert ARRAY_SIZE == 1000
    whole, _, _ = _submission(plan, tmp_path)
    assert _arrays(whole) == [("0-4%64", 0), ("0-9%64", 5)]


def test_ver123_the_collecting_job_holds_the_limits_and_directives_of_the_members(
    plan: SweepPlan, tmp_path: Path
) -> None:
    _, member, collector = _submission(
        plan,
        tmp_path,
        time="00:30:00",
        directives=["account=lab", "--partition=short", "exclusive"],
        runs=tmp_path / "runs",
    )
    shared = [
        f"#SBATCH --chdir={tmp_path}",
        "#SBATCH --cpus-per-task=1",
        "#SBATCH --time=00:30:00",
        "#SBATCH --account=lab",
        "#SBATCH --partition=short",
        "#SBATCH --exclusive",
    ]
    for script in (member, collector):
        assert [line for line in script.splitlines() if line in shared] == shared
    logs = tmp_path / "slurm-logs"
    assert f"#SBATCH --output={logs}/%x-%A_%a.out" in member
    assert "#SBATCH --job-name=grid-collect\n" in collector
    assert f"#SBATCH --output={logs}/%x-%j.out" in collector
    assert _command(member, "run")[-4:-2] == ["--runs", str(tmp_path / "runs")]


@pytest.mark.parametrize("value", ["my lab", "my'lab", 'my"lab', "lab#1", "lab%1", "lab\n"])
def test_ver123_a_directive_slurm_would_not_read_as_written_is_refused_by_name(
    plan: SweepPlan, tmp_path: Path, value: str
) -> None:
    with pytest.raises(InvalidValueError, match="--account"):
        _submission(plan, tmp_path, directives=[f"account={value}x"])


def test_ver123_a_working_folder_slurm_cannot_be_given_is_refused_and_a_paths_space_quoted(
    plan: SweepPlan, tmp_path: Path
) -> None:
    spaced = tmp_path / "my sweeps"
    with pytest.raises(InvalidValueError):
        _submission(plan, spaced)
    files = slurm(
        plan,
        spaced / "plan.json",
        store=spaced / "store",
        runs=spaced / "runs",
        workdir=tmp_path,
        out=spaced / "submit.sh",
    )
    submit, member, collector = files.values()
    run, collect = _command(member, "run"), _command(collector, "collect")
    assert run[3:8] == [
        *(str(spaced / "plan.json"), "--store", str(spaced / "store")),
        *("--runs", str(spaced / "runs")),
    ]
    assert collect[3:6] == [str(spaced / "plan.json"), "--store", str(spaced / "store")]
    assert f"'{spaced / 'submit.member.sbatch'}')" in submit
    assert f"'{spaced / 'submit.collect.sbatch'}')" in submit


@pytest.mark.skipif(sys.platform == "win32", reason="the script is bash, for a cluster")
def test_ver123_a_submission_to_a_named_cluster_still_chains_every_job(tmp_path: Path) -> None:
    submit, _, _ = _submission(_planned(tmp_path, WAVED), tmp_path)
    (tmp_path / "submit.sh").write_text(submit, encoding="utf-8")
    # What sbatch --parsable prints where a cluster is named: the job, a semicolon, the cluster.
    sent = tmp_path / "sent"
    sent.touch()
    sbatch = tmp_path / "bin" / "sbatch"
    sbatch.parent.mkdir()
    sbatch.write_text(
        f'#!/bin/bash\necho "$*" >> {shlex.quote(str(sent))}\n'
        f'echo "$(wc -l < {shlex.quote(str(sent))} | tr -d " ");genius"\n',
        encoding="utf-8",
    )
    sbatch.chmod(0o755)
    path = f"{sbatch.parent}{os.pathsep}{os.environ['PATH']}"
    said = subprocess.run(
        ["bash", str(tmp_path / "submit.sh")],
        env={**os.environ, "PATH": path},
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    ).stdout
    after = [
        re.findall(r"--dependency=(\S+)", line)
        for line in sent.read_text(encoding="utf-8").splitlines()
    ]
    assert after == [[], ["afterany:1"], ["afterany:2"], ["afterany:3"]]
    assert "The last job, 4, collects" in said


# -- shell --------------------------------------------------------------------


def test_ver123_the_shell_script_runs_every_wave_goes_on_after_one_fails_and_keeps_its_code(
    tmp_path: Path,
) -> None:
    plan = _planned(tmp_path, WAVED)
    spaced = tmp_path / "my runs"
    files = shell(
        plan,
        spaced / "plan.json",
        store=spaced / "store",
        runs=spaced / "runs",
        workdir=spaced,
        out=spaced / "run.sh",
        workers=3,
    )
    ((path, script),) = files.items()
    assert path == spaced / "run.sh"
    assert "WORKERS=${WORKERS:-3}\n" in script
    # A wave through xargs would drop its other points where one dies of a signal.
    assert "xargs" not in script
    assert "set -e" not in script
    given = [line for line in script.splitlines() if line.startswith("nanopnp ")]
    assert all(line.endswith(" || status=$?") for line in given)
    commands = [shlex.split(line.removesuffix(" || status=$?")) for line in given]
    shared = [str(spaced / "plan.json"), "--store", str(spaced / "store")]
    assert commands == [
        *(
            [
                *("nanopnp", "sweep", "run", *shared, "--runs", str(spaced / "runs")),
                *("--wave", str(wave), "--workers", "$WORKERS"),
            ]
            for wave in range(3)
        ),
        ["nanopnp", "sweep", "collect", *shared, "--csv"],
    ]
    assert script.endswith('\nexit "$status"\n')


def test_ver123_every_script_pins_the_threads_and_holds_no_carriage_return(
    plan: SweepPlan, tmp_path: Path
) -> None:
    local = shell(
        plan, tmp_path / "plan.json", store=tmp_path, workdir=tmp_path, out=tmp_path / "run.sh"
    )
    for script in (*_submission(plan, tmp_path), *local.values()):
        assert script.startswith("#!/bin/bash\n")
        assert "\r" not in script
        assert all(f"{name}=1" in script for name in THREAD_VARIABLES)
