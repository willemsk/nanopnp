"""VER-78 (i): every declared setting reaches its section, its search and its file."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from nanopnp.api.project import Project
from nanopnp.gui.web import settings
from nanopnp.gui.web.settings import SETTINGS, SETTINGS_FILENAME, Settings

# A value away from the default for each setting; a setting declared without one fails here.
CHANGED: dict[str, Any] = {
    "theme": "dark",
    "accent": "amber",
    "density": "compact",
    "spacing": "tight",
    "viewer_background": "white",
    "charge_colours": "red-positive",
    "reduced_motion": "on",
    "keys": {"palette": "Ctrl+Shift+K"},
    "confirm": False,
    "recent_projects": 3,
    "open_last_project": False,
    "library_folder": str(Path(__file__).resolve().parent),
    "store_cap_gb": 2.5,
    "watch_store_folders": True,
    "solves_at_once": 2,
    "threads_per_solve": 4,
    "significant_figures": 6,
    "number_style": "powers",
    "units": "si",
    "fetch_structures": True,
}

INVALID = ["not", "a", "value"]


@pytest.fixture
def config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "config"
    monkeypatch.setenv("NANOPNP_CONFIG", str(folder))
    return folder


@pytest.mark.parametrize("identifier", sorted(SETTINGS))
def test_ver78_every_declared_setting_reaches_its_search_and_its_file(
    identifier: str, config: Path, tmp_path: Path
) -> None:
    setting = SETTINGS[identifier]
    assert setting.validate(setting.default) == setting.default
    assert setting in settings.rows(setting.section)
    for word in setting.keywords:
        assert setting in settings.search(word), word

    changed = CHANGED[identifier]
    assert changed != setting.default
    settings.save(Settings().with_user(identifier, changed))
    assert settings.load().value(identifier) == changed

    if setting.per_project:
        project = Project.create(tmp_path / "project")
        project.window.save_setting(identifier, changed)
        reopened = Project.open(project.root)
        mine = Settings().with_project(reopened.window.settings)
        assert mine.value(identifier) == changed
        assert mine.source(identifier) == "project"
    else:
        assert Settings().with_project({identifier: changed}).value(identifier) == setting.default

    # One entry that fails its check is dropped; the file's other entries stay.
    other = next(key for key in CHANGED if key != identifier)
    (config / SETTINGS_FILENAME).write_text(
        yaml.safe_dump({identifier: INVALID, other: CHANGED[other]}), encoding="utf-8"
    )
    read = settings.load()
    assert read.value(identifier) == setting.default
    assert read.value(other) == CHANGED[other]


def test_ver78_a_settings_file_that_does_not_read_is_kept_and_not_written_over(
    config: Path,
) -> None:
    location = config / SETTINGS_FILENAME
    looped = b"theme: dark\nkeys: &keys\n  again: *keys\n"  # YAML, and refused as it is read
    for torn in (b"density: compact\nkeys: [\n", b"theme: dark  # d\xe9j\xe0\n", looped):
        location.parent.mkdir(parents=True, exist_ok=True)
        location.write_bytes(torn)
        settings.save(settings.load().with_user("confirm", False))
        assert settings.load().value("confirm") is False
        assert location.with_name(f"{SETTINGS_FILENAME}.bak").read_bytes() == torn
