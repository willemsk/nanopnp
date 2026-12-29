"""The suite's own run once a test ends its worker, as a test past its bound on Windows does."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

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


# Runs until the ended worker's replacement starts, so this worker is the one a file waits for.
WAITS_FOR_THE_REPLACEMENT = """
import time
from pathlib import Path


def test_waits():
    deadline = time.monotonic() + 60.0
    while not Path(__file__).with_name("replaced").exists():
        assert time.monotonic() < deadline
        time.sleep(0.05)  # noqa: TID251 - a poll that ends on its condition or its deadline
"""

# The suite's own scheduler, and a file that says the third worker, the replacement, has started.
CONFTEST = """
import os
from pathlib import Path

from tests.conftest import pytest_xdist_make_scheduler


def pytest_sessionstart():
    if os.environ.get("PYTEST_XDIST_WORKER") == "gw2":
        Path(__file__).with_name("replaced").touch()
"""


def _run(
    folder: Path, files: dict[str, str], dist: str = "loadfile"
) -> subprocess.CompletedProcess[str]:
    for name, text in {"pytest.ini": "[pytest]\n", "conftest.py": CONFTEST, **files}.items():
        (folder / name).write_text(text, encoding="utf-8")
    # An outer run's own variables would make this one a worker of it.
    environment = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    environment["PYTHONPATH"] = str(REPOSITORY)
    return subprocess.run(
        [sys.executable, "-m", "pytest", "-n", "2", "--dist", dist, "-p", "no:cacheprovider"],
        cwd=folder,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=RUN_WAIT_S,
        check=False,
    )


def _passing(tests: int) -> str:
    return "".join(f"def test_{each}():\n    pass\n\n\n" for each in range(tests))


def test_a_test_that_ends_its_worker_runs_once_is_named_and_leaves_no_test_unrun(
    tmp_path: Path,
) -> None:
    # A run that hung so spent its leg's whole limit three nights running, and named no test.
    larger, smaller = 6, 12
    # xdist queued again each file the dead worker had finished, and a worker given one never woke.
    others = {
        f"test_other_{number}.py": _passing(4 if number < larger else 1)
        for number in range(larger + smaller)
    }
    ran = _run(tmp_path, {"test_ends.py": ENDS_ITS_WORKER, **others})
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "crashed while running 'test_ends.py::test_ends_its_worker'" in ran.stdout
    assert f"1 failed, {4 * larger + smaller + 2} passed" in ran.stdout
    assert (tmp_path / "ran").read_text(encoding="utf-8") == "ran\n"


def test_a_test_that_ends_its_worker_runs_once_where_another_worker_takes_its_file_at_once(
    tmp_path: Path,
) -> None:
    # The queue is empty and the other worker holds two tests, so xdist gives it the file as the
    # worker ends, before any hook: it would run the test again and end with it.
    ends = ENDS_ITS_WORKER.replace("def test_before():\n    pass\n\n\n", "")
    files = {"test_a.py": WAITS_FOR_THE_REPLACEMENT, "test_z.py": ends}
    files |= {f"test_{name}.py": _passing(1) for name in "bcd"}
    files |= {"pytest.ini": "[pytest]\naddopts = --no-loadscope-reorder\n"}
    ran = _run(tmp_path, files)
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "1 failed, 5 passed" in ran.stdout, ran.stdout
    assert (tmp_path / "ran").read_text(encoding="utf-8") == "ran\n"


# Ends the worker between the scheduler's look at it and its send, by that send's number: it lets
# the test that ends its worker go on, or ends the worker itself where no test is to.
ENDS_AT_A_SEND = """
from itertools import count

from xdist.workermanage import WorkerController

SENDS = count(1)
send = WorkerController.send_runtest_some


def send_once_the_worker_ended(node, indices):
    if next(SENDS) == {number}:
        Path(__file__).with_name("sending").touch()
        if {kill}:
            node.gateway._io.popen.kill()
        node.gateway._io.popen.wait(60.0)
    send(node, indices)


WorkerController.send_runtest_some = send_once_the_worker_ended
"""

WAITS_FOR_THE_SEND = """    deadline = time.monotonic() + 60.0
    while not Path(__file__).with_name("sending").exists():
        assert time.monotonic() < deadline
        time.sleep(0.05)  # noqa: TID251 - a poll that ends on its condition or its deadline
    os._exit(1)
"""


def test_a_file_sent_to_a_worker_that_just_ended_goes_to_another_and_the_run_goes_on(
    tmp_path: Path,
) -> None:
    # The send raised out of the scheduler, so the run stopped there and named no test. The first
    # three sends start the two workers; the fourth follows `test_before`.
    ends = ENDS_ITS_WORKER.replace("    os._exit(1)\n", WAITS_FOR_THE_SEND)
    files = {"test_a.py": WAITS_FOR_THE_REPLACEMENT, "test_ends.py": "import time\n" + ends}
    files |= {f"test_{name}.py": _passing(1) for name in "xyz"}
    files |= {"pytest.ini": "[pytest]\naddopts = --no-loadscope-reorder\n"}
    files |= {"conftest.py": CONFTEST + ENDS_AT_A_SEND.format(number=4, kill=False)}
    ran = _run(tmp_path, files)
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "crashed while running 'test_ends.py::test_ends_its_worker'" in ran.stdout
    assert "1 failed, 6 passed" in ran.stdout, ran.stdout
    assert (tmp_path / "ran").read_text(encoding="utf-8") == "ran\n"


@pytest.mark.parametrize("dist", ["loadfile", "load", "worksteal"])
def test_a_worker_that_ends_before_its_first_file_leaves_no_test_unrun_and_blames_none(
    tmp_path: Path, dist: str
) -> None:
    files = {f"test_{name}.py": _passing(2) for name in "abcd"}
    files |= {"conftest.py": CONFTEST + ENDS_AT_A_SEND.format(number=1, kill=True)}
    ran = _run(tmp_path, files, dist)
    assert "node down" in ran.stdout, ran.stdout
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert "8 passed" in ran.stdout, ran.stdout


def test_tests_sent_to_a_worker_that_ends_between_two_sends_run_once(tmp_path: Path) -> None:
    # The third send follows the first test. Its worker holds one more, which waits for the next
    # test's name and is taken for the one that ended it; the two sent then went out twice.
    files = {"test_a.py": _passing(8)}
    files |= {"conftest.py": CONFTEST + ENDS_AT_A_SEND.format(number=3, kill=True)}
    ran = _run(tmp_path, files, "load")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "1 failed, 7 passed" in ran.stdout, ran.stdout


# Runs until its worker is ended, once it has said that it runs.
WAITS_TO_BE_ENDED = """
from pathlib import Path
from threading import Event


def test_waits():
    Path(__file__).with_name("waiting").touch()
    assert Event().wait(60.0), "its worker was not ended"
"""

# Ends the worker between the scheduler's look at its queue and its asking for tests back, once
# `test_waits` runs in it: a worker ended before that is blamed on no test, and `test_waits` would
# run again elsewhere. Another ask, as the replacement's, ends no worker.
ENDS_AT_A_STEAL = """
import time

from xdist.workermanage import WorkerController

WAITING = Path(__file__).with_name("waiting")
ENDED = Path(__file__).with_name("ended")
send = WorkerController.send_steal


def send_once_the_worker_ended(node, indices):
    if not ENDED.exists():
        deadline = time.monotonic() + 60.0
        while not WAITING.exists():
            assert time.monotonic() < deadline
            time.sleep(0.05)  # noqa: TID251 - a poll that ends on its condition or its deadline
        node.gateway._io.popen.kill()
        node.gateway._io.popen.wait(60.0)
        ENDED.touch()
    send(node, indices)


WorkerController.send_steal = send_once_the_worker_ended
"""


def test_a_worker_that_ends_as_tests_are_asked_back_leaves_no_other_test_unrun(
    tmp_path: Path,
) -> None:
    # The first worker's first test runs until its worker ends, so the second worker asks for the
    # first one's tests, and the ask's error stopped the run.
    files = {"test_a.py": WAITS_TO_BE_ENDED + "\n\n" + _passing(9)}
    files |= {"conftest.py": CONFTEST + ENDS_AT_A_STEAL}
    ran = _run(tmp_path, files, "worksteal")
    assert ran.returncode == 1, ran.stdout + ran.stderr
    assert "crashed while running 'test_a.py::test_waits'" in ran.stdout, ran.stdout
    assert "1 failed, 9 passed" in ran.stdout, ran.stdout


# The first worker given a file takes it and ends before it starts a test: each worker waits before
# its first test until that one's channel has closed.
ENDS_WITH_ITS_FILE = """
import time
from contextlib import suppress

import pytest
from xdist.workermanage import WorkerController

ENDED = Path(__file__).with_name("ended")
send = WorkerController.send_runtest_some


def send_then_end(node, indices):
    send(node, indices)
    if not ENDED.exists():
        node.gateway._io.popen.kill()
        with suppress(EOFError, node.channel.RemoteError):
            node.channel.waitclose(60.0)
        ENDED.touch()


WorkerController.send_runtest_some = send_then_end


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop():
    deadline = time.monotonic() + 60.0
    while "PYTEST_XDIST_WORKER" in os.environ and not ENDED.exists():
        assert time.monotonic() < deadline
        time.sleep(0.05)  # noqa: TID251 - a poll that ends on its condition or its deadline
"""


@pytest.mark.parametrize("dist", ["loadfile", "load", "worksteal"])
def test_a_worker_that_ends_with_a_file_it_never_started_leaves_no_test_unrun_and_blames_none(
    tmp_path: Path, dist: str
) -> None:
    # The send went through, so the file's first test was named as the one that ended the worker,
    # and never ran. On Windows a killed worker's pipe outlives the venv's launcher that is killed.
    files = {f"test_{name}.py": _passing(2) for name in "abcd"}
    files |= {"conftest.py": CONFTEST + ENDS_WITH_ITS_FILE}
    ran = _run(tmp_path, files, dist)
    assert "node down" in ran.stdout, ran.stdout
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert "8 passed" in ran.stdout, ran.stdout


ENDS_EVERY_WORKER = """
import pytest


@pytest.hookimpl(tryfirst=True)
def pytest_runtestloop():
    if "PYTEST_XDIST_WORKER" in os.environ:
        os._exit(1)
"""


def test_a_run_whose_workers_all_end_before_a_test_fails_though_no_test_did(tmp_path: Path) -> None:
    # No test is named for a worker that started none, so the run ended with no failure to count.
    files = {f"test_{name}.py": _passing(1) for name in "ab"}
    files |= {"pytest.ini": "[pytest]\naddopts = --max-worker-restart=1\n"}
    files |= {"conftest.py": CONFTEST + ENDS_EVERY_WORKER}
    ran = _run(tmp_path, files)
    assert "maximum crashed workers reached" in ran.stdout, ran.stdout
    assert ran.returncode == 1, ran.stdout + ran.stderr


# The second worker ends before it has collected, once the first one's tests have been counted.
ENDS_BEFORE_IT_COLLECTS = """
import time

COUNTED = Path(__file__).with_name("counted")


def pytest_xdist_node_collection_finished():
    COUNTED.touch()


def pytest_collection():
    if os.environ.get("PYTEST_XDIST_WORKER") == "gw1":
        deadline = time.monotonic() + 60.0
        while not COUNTED.exists():
            assert time.monotonic() < deadline
            time.sleep(0.05)  # noqa: TID251 - a poll that ends on its condition or its deadline
        os._exit(1)
"""


def test_a_run_that_ends_before_every_worker_collected_fails_though_no_test_did(
    tmp_path: Path,
) -> None:
    # No test had been given out, so none waited: the run exited 0 with "no tests ran".
    files = {f"test_{name}.py": _passing(1) for name in "ab"}
    files |= {"pytest.ini": "[pytest]\naddopts = --max-worker-restart=0\n"}
    files |= {"conftest.py": CONFTEST + ENDS_BEFORE_IT_COLLECTS}
    ran = _run(tmp_path, files)
    assert "no tests ran" in ran.stdout, ran.stdout
    assert ran.returncode == 1, ran.stdout + ran.stderr
