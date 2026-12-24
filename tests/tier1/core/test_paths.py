"""Paths in shown text: a project's own folder is left out of them on every platform."""

from __future__ import annotations

import os
from pathlib import Path, PurePosixPath, PureWindowsPath

import pytest

from nanopnp.core import paths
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


def test_ver124_m_a_correction_file_added_or_removed_is_listed_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(paths, "CORRECTIONS_DIR", tmp_path / "corrections")
    assert paths.available_corrections() == ()
    folder = tmp_path / "corrections"
    folder.mkdir()
    moved = folder.stat().st_mtime
    for listed in (("a",), ("a", "b"), ("b",)):
        for name in ("a", "b"):
            file = folder / f"{name}.yaml"
            if name in listed:
                file.touch()
            else:
                file.unlink(missing_ok=True)
        # A step of the file system's clock may hold both changes.
        moved += 2.0
        os.utime(folder, (moved, moved))
        assert paths.available_corrections() == listed
