from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from tests import REPOSITORY

pytestmark = pytest.mark.skipif(
    sys.platform == "win32", reason="the script runs on ubuntu, in its bash"
)

SCRIPT = REPOSITORY / ".github" / "scripts" / "comparison_passed.sh"

# One file under each path of section 7.6's NOTE on the comparison, and under each that it leaves
# out.
COMPARED = (
    "src/nanopnp/solve/newton.py",
    "data/corrections/nacl.yaml",
    "data/validation/clya-as-marks.yaml",
    "uv.lock",
    "src/nanopnp_dev/comparison/accepted.yaml",
    "src/nanopnp_dev/comparison/sets.py",
    "src/nanopnp_dev/paper.py",
    "src/nanopnp_dev/reference_files.py",
    "src/nanopnp_dev/reference_index.py",
    "src/nanopnp_dev/rest.py",
    "docs/validation/cases/clya-0.5M-plus50mV.case.yaml",
)
LEFT_OUT = (
    "src/nanopnp/gui/app.py",
    "src/nanopnp/cli/main.py",
    "src/nanopnp/agent/server.py",
    "data/validation/clya-as.yaml",
    "docs/index.md",
    "src/nanopnp_dev/speedup.py",
)

# It prints the runs that it was given, where it is asked for those that passed.
GH = """#!/usr/bin/env bash
case " $* " in
    *" --event workflow_dispatch --status success "*) cat "$RUNS" ;;
    *) echo "asked for other runs: $*" >&2; exit 1 ;;
esac
"""


def _git(folder: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t@example.org", *args],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
    )
    return done.stdout.strip()


def _commit(folder: Path, *changed: str) -> str:
    for name in changed:
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        before = path.read_text(encoding="utf-8") if path.exists() else ""
        path.write_text(f"{before}a line\n", encoding="utf-8")
    _git(folder, "add", "-A")
    _git(folder, "-c", "commit.gpgsign=false", "commit", "--quiet", "--no-verify", "-m", "change")
    return _git(folder, "rev-parse", "HEAD")


@pytest.fixture
def repository(tmp_path: Path) -> Path:
    """Return a clone whose origin it can fetch a commit of no branch from."""
    origin = tmp_path / "origin"
    origin.mkdir()
    _git(origin, "init", "--quiet", "--initial-branch=main")
    _git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
    _commit(origin, *COMPARED, *LEFT_OUT)
    _git(tmp_path, "clone", "--quiet", str(origin), "clone")
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "gh").write_text(GH, encoding="utf-8")
    (tmp_path / "bin" / "gh").chmod(0o755)
    return tmp_path / "clone"


def _passed(
    folder: Path, *runs: tuple[str, str], ref: str = "HEAD", stand_in: Path | None = None
) -> tuple[bool, str]:
    """Return whether the script lets a commit through, and what it says."""
    beside = stand_in or folder.parent
    (beside / "runs").write_text(
        "".join(f"{sha} {title}\n" for sha, title in runs), encoding="utf-8"
    )
    done = subprocess.run(
        ["bash", str(SCRIPT), ref],
        cwd=folder,
        env={
            **os.environ,
            "PATH": f"{beside / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "RUNS": str(beside / "runs"),
        },
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode in (0, 1), done.stderr
    return done.returncode == 0, done.stdout + done.stderr


def test_ver158_a_release_passes_on_the_tree_that_a_full_set_passed_on(repository: Path) -> None:
    sha = _git(repository, "rev-parse", "HEAD")
    assert _passed(repository, ("0" * 40, "CI"), (sha, "comparison full"))[0]


@pytest.mark.parametrize("name", LEFT_OUT)
def test_ver158_a_change_that_moves_no_verdict_keeps_the_set_that_passed(
    name: str, repository: Path
) -> None:
    sha = _git(repository, "rev-parse", "HEAD")
    _commit(repository, name)
    assert _passed(repository, (sha, "comparison full"))[0]


@pytest.mark.parametrize("name", COMPARED)
def test_ver158_a_release_is_refused_where_what_gives_the_verdict_changed_since(
    name: str, repository: Path
) -> None:
    sha = _git(repository, "rev-parse", "HEAD")
    _commit(repository, name)
    passed, words = _passed(repository, (sha, "comparison full"))
    assert not passed and "-f comparison=full" in words


def test_ver158_a_release_is_refused_where_no_full_set_passed(repository: Path) -> None:
    sha = _git(repository, "rev-parse", "HEAD")
    assert not _passed(repository)[0]
    assert not _passed(repository, (sha, "comparison nightly"), (sha, "CI"))[0]


def test_ver158_a_set_that_passed_on_a_branch_since_deleted_still_counts(
    repository: Path,
) -> None:
    # The run's commit has another parent than the tag, as a rebased branch's has, and the clone
    # lacks it.
    origin = repository.parent / "origin"
    _git(origin, "checkout", "--quiet", "-b", "close")
    sha = _commit(origin, "docs/index.md")
    _git(origin, "checkout", "--quiet", "main")
    _git(origin, "branch", "--quiet", "-D", "close")
    assert _passed(repository, (sha, "comparison full"))[0]
    # One that cannot be fetched is passed over.
    passed, words = _passed(repository, ("1" * 40, "comparison full"), (sha, "comparison full"))
    assert passed and "could not be fetched" in words


def test_ver158_a_path_that_was_moved_away_is_refused_and_not_passed_over(
    repository: Path,
) -> None:
    _git(repository, "mv", "src/nanopnp_dev/paper.py", "src/nanopnp_dev/article.py")
    sha = _commit(repository)
    passed, words = _passed(repository, (sha, "comparison full"))
    assert not passed and "holds no src/nanopnp_dev/paper.py" in words


def test_ver158_each_path_of_the_script_names_something_in_this_repository(
    repository: Path,
) -> None:
    sha = _git(REPOSITORY, "rev-parse", "HEAD")
    passed, words = _passed(
        REPOSITORY, (sha, "comparison full"), ref=sha, stand_in=repository.parent
    )
    assert passed, words


def test_ver158_a_milestone_is_checked_before_it_is_published_however_it_was_started() -> None:
    path = REPOSITORY / ".github" / "workflows" / "release.yml"
    job = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]["release"]
    runs = [str(step.get("run", "")) for step in job["steps"]]
    [check] = [at for at, run in enumerate(runs) if "comparison_passed.sh" in run]
    [publish] = [at for at, run in enumerate(runs) if "gh release create" in run]
    assert check < publish
    step = job["steps"][check]
    assert "continue-on-error" not in step
    assert re.search(r"outputs\.milestone == 'true'", step["if"])
    assert "inputs" not in step["if"] and "event" not in step["if"]
    # Without this the script cannot list the runs.
    assert job["permissions"]["actions"] == "read"
