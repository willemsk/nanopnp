"""The suite's own run once a test ends its worker, as a test past its bound on Windows does."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from tests import REPOSITORY

RUN_WAIT_S = 120.0

# Three tests: after the larger files, which each worker takes first, and before the smaller ones,
# which still wait when its worker ends.
ENDS_ITS_WORKER = """
import os
from pathlib import Path


def test_before():
    pass


def test_ends_its_worker():
    with Path(__file__).with_name("ran").open("a") as ran:
        ran.write("ran\\n")
    os._exit(1)


def test_after():
    pass
"""


def test_a_test_that_ends_its_worker_runs_once_is_named_and_leaves_no_test_unrun(
    tmp_path: Path,
) -> None:
    # A run that hung here spent its leg's whole limit three nights running, and named no test.
    larger, smaller = 6, 12
    (tmp_path / "pytest.ini").write_text("[pytest]\n", encoding="utf-8")
    (tmp_path / "conftest.py").write_text(
        "from tests.conftest import pytest_handlecrashitem\n", encoding="utf-8"
    )
    (tmp_path / "test_ends.py").write_text(ENDS_ITS_WORKER, encoding="utf-8")
    # xdist queued again each file the dead worker had finished, and a worker given one never woke.
    for number in range(larger + smaller):
        tests = 4 if number < larger else 1
        (tmp_path / f"test_other_{number}.py").write_text(
            "".join(f"def test_{each}():\n    pass\n\n\n" for each in range(tests)),
            encoding="utf-8",
        )
    # An outer run's own variables would make this one a worker of it.
    environment = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    environment["PYTHONPATH"] = str(REPOSITORY)
    ran = subprocess.run(
        [sys.executable, "-m", "pytest", "-n", "2", "--dist", "loadfile", "-p", "no:cacheprovider"],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=RUN_WAIT_S,
        check=False,
    )
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "crashed while running 'test_ends.py::test_ends_its_worker'" in ran.stdout
    assert f"1 failed, {4 * larger + smaller + 2} passed" in ran.stdout
    assert (tmp_path / "ran").read_text(encoding="utf-8") == "ran\n"
