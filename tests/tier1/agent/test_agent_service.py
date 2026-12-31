"""The service of the assistant in the page, its switch, and what cannot reach it (VER-147)."""

from __future__ import annotations

import logging
import shutil
import socket
from pathlib import Path
from typing import Any

import pytest
import yaml

import nanopnp.agent.actions as actions
from nanopnp import Project
from nanopnp.agent.chat.service import (
    Service,
    read_service,
    service_file,
    set_service,
    switch_off,
    switch_on,
)
from nanopnp.core.errors import InvalidValueError
from tests.tier1.agent.test_agent_actions import asked
from tests.tier1.agent.test_agent_budget import aimed_at, base, config, names_in

__all__ = ["base", "config"]

ADDRESS = "https://models.example.org/v1"
OPENAI = f"{ADDRESS}/chat/completions"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    return Project.create(tmp_path / "project").root


def _set(root: Path, **changed: str) -> Service:
    given = {"address": ADDRESS, "format": "openai", "model": "small"} | changed
    return set_service(root, address=given["address"], format=given["format"], model=given["model"])


def _on(root: Path) -> bool:
    service = read_service(root)
    return service is not None and service.on


@pytest.mark.parametrize(
    ("address", "format", "endpoint"),
    [
        (f" {ADDRESS}/ ", "openai", OPENAI),
        (
            "HTTPS://Models.Example.org/V1",
            "openai",
            "https://models.example.org/V1/chat/completions",
        ),
        ("http://localhost:11434/v1", "openai", "http://localhost:11434/v1/chat/completions"),
        ("http://127.0.0.1:8080", "openai", "http://127.0.0.1:8080/chat/completions"),
        ("http://[::1]:8080/v1", "openai", "http://[::1]:8080/v1/chat/completions"),
        ("https://api.example.org", "anthropic", "https://api.example.org/v1/messages"),
        ("https://api.example.org/v1/", "anthropic", "https://api.example.org/v1/messages"),
    ],
)
def test_ver147_a_the_address_shown_is_the_whole_one_that_a_request_goes_to(
    address: str, format: str, endpoint: str, root: Path
) -> None:
    made = _set(root, address=address, format=format)
    assert made.endpoint == endpoint
    assert not made.on
    assert read_service(root) == made


@pytest.mark.parametrize(
    "address",
    [
        "http://models.example.org/v1",
        "http://192.168.1.4:11434/v1",
        "http://localhost.example.org/v1",
        "http://127.0.0.1.example.org/v1",
        "http://127.0.0.1@example.org/v1",
        "https://user@models.example.org/v1",
        "https://user:secret@models.example.org/v1",
        "https://models.example.org/v1?key=secret",
        "https://models.example.org/v1?",
        "https://models.example.org/v1#secret",
        "https://models.example.org/v1\nsecret",
        "https://models.example.org\\@localhost/v1",
        "https://models.example.org:99999/v1",
        "https://models.example.org:0/v1",
        "https://m\u043edels.example.org/v1",
        "https://model\u017f.example.org/v1",
        "ftp://localhost/v1",
        "file:///etc/passwd",
        "models.example.org/v1",
        "https:///v1",
        "",
    ],
)
def test_ver147_b_an_address_that_would_show_the_key_is_refused_before_a_connection(
    address: str, root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def connected(*_: object, **__: object) -> socket.socket:
        raise AssertionError("a connection was made")

    monkeypatch.setattr(socket, "create_connection", connected)
    stood = _set(root)
    with pytest.raises(InvalidValueError) as error:
        _set(root, address=address)
    assert "secret" not in str(error.value)
    assert read_service(root) == stood
    # Nor does a file that holds it, written by hand, name a service.
    held = yaml.safe_load(service_file(root).read_text(encoding="utf-8"))
    whole = f"{address}/chat/completions"
    service_file(root).write_text(
        yaml.safe_dump(held | {"address": address, "switched_on": whole}), encoding="utf-8"
    )
    assert read_service(root) is None


def test_ver147_a_a_changed_address_or_format_asks_again_and_a_changed_model_does_not(
    root: Path,
) -> None:
    _set(root)
    switch_on(root, OPENAI)
    assert _on(root)
    assert _set(root, model="large").on
    assert not _set(root, address="https://other.example.org/v1").on
    # The first address again was not confirmed again.
    assert not _set(root).on
    switch_on(root, OPENAI)
    assert not _set(root, format="anthropic").on
    # A page left open shows the address of before, and confirms nothing by it.
    with pytest.raises(InvalidValueError, match="has changed to"):
        switch_on(root, OPENAI)
    assert not _on(root)
    _set(root)
    switch_on(root, OPENAI)
    switched = switch_off(root)
    assert switched is not None
    assert not switched.on
    assert not _on(root)


def test_ver147_a_nothing_is_switched_on_without_a_service_or_for_another_project(
    root: Path, tmp_path: Path
) -> None:
    with pytest.raises(InvalidValueError, match="No service"):
        switch_on(root, OPENAI)
    assert switch_off(root) is None
    assert not service_file(root).exists()
    _set(root)
    switch_on(root, OPENAI)
    second = Project.create(tmp_path / "second").root
    assert read_service(second) is None
    # A project that is moved leaves its switch behind, and a copy of the file is none of its own.
    moved = Path(shutil.move(root, tmp_path / "moved"))
    assert read_service(moved) is None
    shutil.copy(service_file(root), service_file(moved))
    assert read_service(moved) is None


@pytest.mark.parametrize(
    "text", [b"\xff", b"format: [", b"{}", b"- one"], ids=["bytes", "yaml", "empty", "list"]
)
def test_ver147_a_a_file_that_does_not_read_switches_nothing_on(
    text: bytes, root: Path, caplog: pytest.LogCaptureFixture
) -> None:
    _set(root)
    switch_on(root, OPENAI)
    service_file(root).write_bytes(text)
    with caplog.at_level(logging.WARNING):
        assert read_service(root) is None
    assert str(service_file(root)) in caplog.text


def test_ver147_c_no_action_that_writes_at_a_place_it_is_given_changes_the_switch(
    base: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = shutil.copytree(base / "solved", tmp_path / "project")
    aimed_at(
        root,
        service_file(root),
        monkeypatch,
        make=lambda: _set(root),
        key="switched_on",
        value=OPENAI,
    )
    assert not _on(root)


def test_ver147_c_no_module_of_the_actions_imports_what_sets_the_switch() -> None:
    modules = names_in(Path(actions.__file__).parent)
    assert len(modules) > 5
    setting = {"set_service", "switch_on", "switch_off", "write_own", "own_file"}
    for module, names in modules.items():
        assert not names & setting, module
        assert not [name for name in names if name.startswith("nanopnp.agent.chat")], module


def test_ver147_c_no_file_of_a_project_switches_the_assistant_on(root: Path) -> None:
    # A project from someone else could hold each of these.
    _set(root)
    switch_on(root, OPENAI)
    file = service_file(root)
    held: dict[str, Any] = yaml.safe_load(file.read_text(encoding="utf-8"))
    for place in (
        root / file.parent.name / file.name,
        root / "agent" / file.parent.name / file.name,
        root / "agent" / "assistant.yaml",
    ):
        place.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(file, place)
    file.unlink()
    for identifier, value in held.items():
        saved = asked(root, "save_setting", {"identifier": identifier, "value": value})
        assert saved.status == "done", saved.message
    assert read_service(root) is None
    _set(root)
    assert not _on(root)
