"""A file the user wrote that expands without end or nests too deep neither hangs nor crashes."""

from __future__ import annotations

from pathlib import Path

import pytest

from nanopnp.api.project import Project
from nanopnp.core.paths import config_root
from nanopnp.gui.web import physics, settings, theme
from nanopnp.gui.web.misread import misread_at, written_body
from nanopnp.gui.web.settings import SETTINGS_FILENAME
from nanopnp.gui.web.study import StudyModel, parsed
from nanopnp.gui.workbench.history import Step, value_changed
from nanopnp.io.case import CaseValidationError
from nanopnp.io.project import PROJECT_FILENAME
from nanopnp.pipeline.run import _moved_case

DEEP = f"geometry: {'[' * 5000}{']' * 5000}\n"
"""Past Python's recursion limit, which no reader of a file expects to be raised."""

ALIASED = "\n".join(
    ["a0: &a0 [1, 1, 1, 1, 1, 1, 1, 1, 1]"]
    + [f"a{n}: &a{n} [{', '.join([f'*a{n - 1}'] * 9)}]" for n in range(1, 14)]
)

TEXTS = pytest.mark.parametrize("text", [DEEP, ALIASED], ids=["deep", "aliased"])


@pytest.fixture
def config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("NANOPNP_CONFIG", str(tmp_path / "config"))
    root = config_root()
    (root / "themes").mkdir(parents=True)
    return root


@TEXTS
def test_a_model_or_study_file_refused_for_its_expansion_gives_the_workbench_no_value(
    tmp_path: Path, text: str
) -> None:
    path = tmp_path / "model.yaml"
    path.write_text(text, "utf-8")
    assert written_body(path) == {}
    assert misread_at(path, tmp_path, ("geometry.membrane.thickness_nm",)) is None
    assert physics._read(path) == {}
    project = Project.create(tmp_path / "project")
    study = project.path("study", "one")
    study.write_text(text, "utf-8")
    assert StudyModel(project, "one").body() == {}


@TEXTS
def test_the_users_settings_and_themes_refused_for_their_expansion_are_ignored(
    config: Path, text: str
) -> None:
    (config / SETTINGS_FILENAME).write_text(f"theme: dark\n{text}", "utf-8")
    (config / "themes" / "mine.yaml").write_text(text, "utf-8")
    assert settings.load().user == {}
    assert theme.load("mine") is None


@TEXTS
def test_an_undo_between_two_texts_refused_for_their_expansion_names_no_value(
    tmp_path: Path, text: str
) -> None:
    files = {tmp_path / PROJECT_FILENAME: (text.encode(), f"{text}\nb: 1\n".encode())}
    assert value_changed(Step("", None, None, files, {}, {})) is None


def test_a_value_typed_that_contains_itself_or_nests_too_deep_stays_its_text() -> None:
    for typed in ("&a [*a]", "[" * 5000 + "]" * 5000):
        assert parsed(typed) == typed


def test_a_moved_runs_case_nested_too_deep_is_refused_by_its_reader(tmp_path: Path) -> None:
    root = tmp_path / "moved"
    run = root / "runs" / "one" / "a"
    run.mkdir(parents=True)
    (root / PROJECT_FILENAME).write_text("", "utf-8")
    recorded = tmp_path / "before" / "runs" / "one" / "a"
    with pytest.raises(CaseValidationError, match=r"case\.yaml"):
        _moved_case(DEEP, recorded, run, "case.yaml")
