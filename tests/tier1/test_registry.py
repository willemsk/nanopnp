"""QR-14: the one registry shape every registry stands on, its refusals and its door."""

from __future__ import annotations

from collections.abc import Callable

import pytest

from nanopnp.core import extensions
from nanopnp.core.errors import InvalidValueError, UnknownNameError
from nanopnp.core.extensions import ExtensionState
from nanopnp.core.registry import Registry


def _refuse_upper(name: str, entry: int) -> None:
    if name.isupper():
        raise InvalidValueError(f"{name!r} is refused")


def _registry(door: str | None = None) -> Registry[int]:
    built: Registry[int] = Registry(
        "probe",
        door=door,
        case_paths=("numerics.probe",),
        first="none",
        admit=_refuse_upper,
        found=lambda: ("shipped",),
    )
    built.register("beta", 2)
    built.register("alpha", 1)
    return built


def _counting_state(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    calls: list[int] = []

    def entry_points() -> list[object]:
        calls.append(1)
        return []

    monkeypatch.setattr(extensions, "_STATE", ExtensionState(entry_points))  # type: ignore[arg-type]
    return calls


def test_qr14_a_taken_name_is_refused_and_its_entry_stays() -> None:
    registry = _registry()
    with pytest.raises(InvalidValueError, match="probe 'alpha' is already registered"):
        registry.register("alpha", 9)
    assert registry.get("alpha") == 1


def test_qr14_an_entry_admit_refuses_leaves_the_registry_unchanged() -> None:
    registry = _registry()
    with pytest.raises(InvalidValueError, match="'GAMMA' is refused"):
        registry.register("GAMMA", 3)
    assert registry.order() == ("beta", "alpha")


def test_qr14_an_unknown_name_is_refused_with_the_registry_case_paths() -> None:
    with pytest.raises(UnknownNameError, match="probe 'gamma' is unknown") as raised:
        _registry().get("gamma")
    assert raised.value.case_paths == ("numerics.probe",)


def test_qr14_a_found_name_is_named_and_never_returned_as_an_entry() -> None:
    registry = _registry()
    assert registry.names() == ("alpha", "beta", "shipped")
    assert registry.find("shipped") is None


def test_qr14_options_put_first_at_the_front_member_or_not() -> None:
    registry = _registry()
    assert registry.options() == ("none", "alpha", "beta", "shipped")
    registry.register("none", 0)
    assert registry.options() == ("none", "alpha", "beta", "shipped")


def test_qr14_order_is_the_order_registered() -> None:
    assert _registry().order() == ("beta", "alpha")


READERS: dict[str, Callable[[Registry[int]], object]] = {
    "names": lambda registry: registry.names(),
    "get": lambda registry: registry.get("alpha"),
    "find": lambda registry: registry.find("alpha"),
    "options": lambda registry: registry.options(),
    "used": lambda registry: registry.used("alpha"),
}


@pytest.mark.parametrize("reader", sorted(READERS))
def test_qr14_a_registry_with_a_door_loads_the_extensions_on_every_read(
    monkeypatch: pytest.MonkeyPatch, reader: str
) -> None:
    registry = _registry(door="probe")
    calls = _counting_state(monkeypatch)
    READERS[reader](registry)
    assert calls == [1]


@pytest.mark.parametrize("reader", sorted(READERS))
def test_qr14_a_registry_without_a_door_loads_nothing(
    monkeypatch: pytest.MonkeyPatch, reader: str
) -> None:
    registry = _registry()
    calls = _counting_state(monkeypatch)
    READERS[reader](registry)
    assert calls == []


def test_qr14_scoped_restores_an_added_and_a_removed_entry() -> None:
    registry = _registry()
    with registry.scoped():
        registry.register("gamma", 3)
        assert registry.remove("alpha") == 1
        assert registry.order() == ("beta", "gamma")
    assert registry.order() == ("beta", "alpha")
    assert registry.find("gamma") is None
