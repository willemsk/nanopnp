"""Paths in shown text: a project's own folder is left out of them on every platform."""

from __future__ import annotations

from pathlib import PurePosixPath, PureWindowsPath

import pytest

from nanopnp.core.paths import without_root

PROJECT = PureWindowsPath("C:\\Users\\an owner\\project")


@pytest.mark.parametrize(
    ("said", "shown"),
    [
        (f"{PROJECT / 'sweeps' / 'plan.json'}: Re-plan it.", "sweeps\\plan.json: Re-plan it."),
        (f"{PROJECT.as_posix()}/studies/a.yaml", "studies/a.yaml"),
        (f"{PROJECT}/studies/a.yaml", "studies/a.yaml"),
        (str(OSError(2, "Not found", str(PROJECT / "a.yaml"))), "[Errno 2] Not found: 'a.yaml'"),
        (f"{PROJECT}-2\\a.yaml and {PROJECT}.", f"{PROJECT}-2\\a.yaml and {PROJECT}."),
    ],
    ids=["native", "forward", "mixed", "doubled", "another-folder"],
)
def test_a_windows_project_folder_does_not_stay_in_the_text_shown(said: str, shown: str) -> None:
    assert without_root(said, PROJECT) == shown


def test_a_posix_project_folder_is_left_out_and_a_backslash_is_a_name() -> None:
    root = PurePosixPath("/home/owner/project")
    said = f"{root}/runs/a and {root}\\b"
    assert without_root(said, root) == f"runs/a and {root}\\b"
