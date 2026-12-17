"""Criterion 21 (RUL-P8.5-4): no fixed wait comes back into the browser tests or their helpers.

Ruff's TID251 refuses a ``time.sleep`` call there; this guard also reads the text, so it refuses
``wait_for_timeout``, ``networkidle``, and a ``time.sleep`` named anywhere off a line that carries
``noqa: TID251`` with its reason, such as one inside a plugin's source held in a string.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests import TESTS

GLOBS = ("gui/**/*.py", "tier1/test_gui_*.py")
ALLOWED = "noqa: TID251"
"""A line carrying this marker states why its sleep is not a fixed wait."""
FEWEST_FILES = 40
"""Fewer files than this means the globs no longer reach the browser tests."""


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
