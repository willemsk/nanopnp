"""Criterion 21 (RUL-P8.5-4): no fixed wait comes back into the browser or the component tests.

Ruff's TID251 refuses a ``time.sleep`` call there; this guard also reads the text, so it refuses
``wait_for_timeout``, ``networkidle``, and a ``time.sleep`` named anywhere off a line that carries
``noqa: TID251`` with its reason, such as one inside a plugin's source held in a string. In the
component tests, ``web/tests/``, it refuses a timer off a line marked ``fixed-wait:`` with its
reason: such a test waits by ``expect.poll``, ``expect.element`` or ``vi.waitFor``.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from tests import REPOSITORY, TESTS

GLOBS = ("gui/**/*.py", "tier1/gui/**/*.py")
ALLOWED = "noqa: TID251"
"""A line carrying this marker states why its sleep is not a fixed wait."""
FEWEST_FILES = 40
"""Fewer files than this means the globs no longer reach the browser tests."""
COMPONENTS = REPOSITORY / "web" / "tests"
TIMER = re.compile(r"\b(?:setTimeout|setInterval)\s*\(")
MARKED = re.compile(r"fixed-wait: \S")
"""A line carrying this marker states why its timer is not a fixed wait."""


def _files() -> list[Path]:
    return sorted({path for glob in GLOBS for path in TESTS.glob(glob)})


@pytest.mark.parametrize("token", ["wait_for_timeout", "networkidle", "time.sleep"])
def test_a_fixed_wait_in_the_browser_tests_is_refused(token: str) -> None:
    files = _files()
    assert len(files) >= FEWEST_FILES, f"read only {len(files)} files"
    hits = [
        f"{path.relative_to(TESTS).as_posix()}:{number}"
        for path in files
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1)
        if token in line and not (token == "time.sleep" and ALLOWED in line)
    ]
    assert hits == []


def _timers(text: str) -> list[int]:
    return [
        number
        for number, line in enumerate(text.splitlines(), start=1)
        if TIMER.search(line) and not MARKED.search(line)
    ]


def test_a_timer_in_the_component_tests_is_refused_off_a_marked_line() -> None:
    files = sorted(COMPONENTS.rglob("*.ts*"))
    assert files
    hits = [
        f"{path.relative_to(REPOSITORY).as_posix()}:{number}"
        for path in files
        for number in _timers(path.read_text(encoding="utf-8"))
    ]
    assert hits == []


def test_a_planted_timer_is_found_and_one_marked_with_its_reason_is_not() -> None:
    planted = "await new Promise((done) => setTimeout(done, 500));"
    assert _timers(f"const a = 1;\n{planted}\nwindow.setInterval (tick, 5);") == [2, 3]
    assert _timers(f"{planted} // fixed-wait: the poll's own interval") == []
    assert _timers(f"{planted} // fixed-wait:") == [1]
    assert _timers('vi.useFakeTimers({ toFake: ["setTimeout"] });') == []
