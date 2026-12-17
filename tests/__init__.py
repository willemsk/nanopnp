"""The test suite: the tiers and the browser suite, importable as ``tests``.

``REPOSITORY`` and ``TESTS`` locate the repository and this folder for every test, so a module's
place in a folder never changes what it reaches.
"""

from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]
"""The repository's root."""

TESTS = REPOSITORY / "tests"
"""This folder."""
