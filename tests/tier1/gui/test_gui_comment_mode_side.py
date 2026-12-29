"""Comment Mode's bundles without a browser: the folders' guards, and what the clean-up keeps."""

from __future__ import annotations

import importlib
import io
import json
import os
from datetime import datetime
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

from nanopnp.core.errors import InvalidValueError
from nanopnp.gui.workbench.interface import Upload
from tests import REPOSITORY

# Comment Mode runs beside the environment, never installed into it: its package is read from its
# folder, and no entry point of it is installed.
TOOL = REPOSITORY / "tools" / "comment-mode"

# A PNG's signature and nothing else: the bundle checks the signature, not the picture.
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
NOW = datetime(2026, 12, 21, 14, 30, 0).astimezone()
HOUR_S = 3600.0


@pytest.fixture
def tool(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    monkeypatch.syspath_prepend(str(TOOL))
    return SimpleNamespace(
        package=importlib.import_module("nanopnp_comment_mode"),
        bundle=importlib.import_module("nanopnp_comment_mode.bundle"),
        clean=importlib.import_module("nanopnp_comment_mode.clean"),
    )


def _upload(data: bytes = PNG) -> Upload:
    return Upload("picture.png", len(data), io.BytesIO(data))


def _capture(bundle: ModuleType, status: str = "pending") -> Any:  # noqa: ANN401
    return bundle.Capture(
        taken="2026-12-21T14:30:00Z",
        viewport=(1280, 800),
        dpr=1.0,
        annotations=[
            bundle.Annotation(
                kind="point",
                tag="physics",
                status=status,
                text="The current has the wrong sign.",
                box=(10.0, 20.0, 0.0, 0.0),
                anchor={"field": "physics.bias_V", "map": {"r_nm": 1.5, "z_nm": -2.0}},
            )
        ],
        telemetry={"state": {"suite": "study", "project": "tube"}},
    )


def _save(bundle: ModuleType, base: Path, session: str = "", status: str = "pending") -> str:
    kept, _ = bundle.save(
        "Wrong sign!", session, _capture(bundle, status), _upload(), _upload(), base=base, now=NOW
    )
    return str(kept.session)


def _age(folder: Path, seconds: float) -> None:
    then = folder.stat().st_mtime - seconds
    for path in [folder, *folder.rglob("*")]:
        os.utime(path, (then, then))


class _Registrar:
    def __init__(self) -> None:
        self.declared: list[int] = []
        self.plugins: list[str] = []

    def written_for(self, version: int) -> None:
        self.declared.append(version)

    def workbench_plugin(self, name: str, folder: Path, **_: object) -> None:
        self.plugins.append(name)


def test_comment_mode_registers_no_plugin_unless_the_dev_tools_are_asked_for(
    tool: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv(tool.package.DEV_TOOLS, raising=False)
    quiet = _Registrar()
    tool.package.register(quiet)
    assert quiet.declared == [0]
    assert quiet.plugins == []
    monkeypatch.setenv(tool.package.DEV_TOOLS, "1")
    asked = _Registrar()
    tool.package.register(asked)
    assert asked.plugins == ["comments"]


def test_a_session_id_that_leaves_the_comments_folder_or_a_title_without_words_is_refused(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    bundle = tool.bundle
    for session in ("..", "../20261221-143000-x", "20261221-143000-../../x", "x", ""):
        with pytest.raises(InvalidValueError):
            bundle.folder(session, tmp_path)
    with pytest.raises(InvalidValueError):
        bundle.slug("!!! ???")
    with pytest.raises(InvalidValueError):
        bundle.save("Title", "", _capture(bundle), _upload(b"GIF89a"), _upload(), base=tmp_path)
    assert not any(tmp_path.iterdir()), "a refused save wrote something"


def test_a_session_numbers_its_captures_in_order_and_its_report_is_the_same_each_time(
    tool: SimpleNamespace, tmp_path: Path
) -> None:
    bundle = tool.bundle
    session = _save(bundle, tmp_path)
    assert session == "20261221-143000-wrong-sign"
    assert _save(bundle, tmp_path, session) == session
    folder = tmp_path / session
    assert sorted(path.name for path in (folder / "captures").iterdir()) == [
        "01-annotated.png",
        "01-raw.png",
        "02-annotated.png",
        "02-raw.png",
    ]
    written = json.loads((folder / "session.json").read_text(encoding="utf-8"))
    assert written["schema"] == bundle.SCHEMA
    assert [capture["number"] for capture in written["captures"]] == [1, 2]
    report = (folder / "REPORT.md").read_text(encoding="utf-8")
    assert report == bundle.report(bundle.read_session(folder))
    assert "field `physics.bias_V`; r = 1.5 nm, z = -2.0 nm" in report
    assert not list(folder.rglob(".*.part")), "a part file was left behind"
    # A second session started in the same second, under the same title, takes a number.
    assert _save(bundle, tmp_path) == "20261221-143000-wrong-sign-2"
    # A tab that kept the id of a session the clean-up removed starts a new one, not a refusal.
    assert _save(bundle, tmp_path, "20261220-090000-removed") == "20261221-143000-wrong-sign-3"


def test_the_clean_up_keeps_a_session_being_written_and_one_with_an_open_comment(
    tool: SimpleNamespace, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bundle, clean = tool.bundle, tool.clean
    fresh = tmp_path / _save(bundle, tmp_path)
    resolved = tmp_path / _save(bundle, tmp_path, status="resolved")
    open_ = tmp_path / _save(bundle, tmp_path, status="pending")
    (tmp_path / "notes").mkdir()
    walked = tmp_path / "qa-20261221-143000"
    walked.mkdir()
    for folder in (resolved, open_, walked):
        _age(folder, 3 * HOUR_S)
    verdicts = {each.folder: each.remove for each in clean.judge(tmp_path, resolved_only=True)}
    assert verdicts == {fresh: False, resolved: True, open_: False, walked: False}
    verdicts = {each.folder: each.remove for each in clean.judge(tmp_path, older_than_days=1)}
    assert verdicts == {fresh: False, resolved: False, open_: False, walked: False}
    monkeypatch.setenv(bundle.FEEDBACK, str(tmp_path))
    assert clean.main(["--dry-run"]) == 0
    assert resolved.is_dir() and open_.is_dir() and walked.is_dir()
    assert clean.main([]) == 0
    assert sorted(path.name for path in tmp_path.iterdir()) == [fresh.name, "notes"]


def test_a_closed_comment_keeps_why_and_leaves_every_other_comment_open(
    tool: SimpleNamespace, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bundle = tool.bundle
    session = _save(bundle, tmp_path)
    _save(bundle, tmp_path, session)
    monkeypatch.setenv(bundle.FEEDBACK, str(tmp_path))
    resolve = importlib.import_module("nanopnp_comment_mode.resolve")
    before = bundle.read_session(tmp_path / session)
    for missing in ("3.1", "1.2", "0.1", "1.0"):
        assert resolve.main([session, missing, "resolved", "x"]) == 1
    assert bundle.read_session(tmp_path / session) == before
    assert resolve.main([session, "2.1", "resolved", "fixed in 1a2b3c4"]) == 0
    after = bundle.read_session(tmp_path / session)
    said = [(each.annotations[0].status, each.annotations[0].note) for each in after.captures]
    assert said == [("pending", ""), ("resolved", "fixed in 1a2b3c4")]
    report = (tmp_path / session / "REPORT.md").read_text(encoding="utf-8")
    assert "Since: fixed in 1a2b3c4" in report
    assert not tool.clean._resolved(tmp_path / session)
