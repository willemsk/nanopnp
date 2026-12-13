"""NUM-13: every solve names its stabilisation mode, and nothing defaults it."""

from __future__ import annotations

from collections.abc import Mapping
from types import SimpleNamespace

import pytest

from nanopnp.core.errors import InvalidValueError

STABILISATION_KEYS = ("stabilisation", "stabilisation_parameters", "stabilisation_provenance")


def test_num13_every_registered_model_names_its_stabilisation_mode() -> None:
    from nanopnp.physics import registry
    from nanopnp.physics.stabilisation import STABILISATIONS, create

    for name in registry.MODELS.names():
        provenance = registry.create(name).provenance
        assert provenance["stabilisation"] in STABILISATIONS.names(), name
        assert isinstance(provenance["stabilisation_parameters"], Mapping), name
        assert isinstance(provenance["stabilisation_provenance"], Mapping), name
        if not registry.declaration(name).transport:
            # No transport term to stabilise: the mode is ``none``, recorded as such.
            assert provenance["stabilisation"] == "none", name
            assert dict(provenance["stabilisation_parameters"]) == {}, name
            assert dict(provenance["stabilisation_provenance"]) == dict(
                create("none").provenance
            ), name


@pytest.mark.parametrize("key", STABILISATION_KEYS)
def test_num13_a_ladder_result_refuses_a_model_that_records_no_mode(key: str) -> None:
    from nanopnp.solve.continuation import LadderResult

    recorded = {
        "stabilisation": "none",
        "stabilisation_parameters": {},
        "stabilisation_provenance": {"mode": "none", "terms": ""},
    }
    del recorded[key]
    model = SimpleNamespace(name="probe", provenance=recorded)
    result = LadderResult(solution=SimpleNamespace(model=model), rungs=(), mesh={})
    with pytest.raises(InvalidValueError) as raised:
        getattr(result, key)
    assert str(raised.value) == (
        f"The model 'probe' records no {key} in its provenance. Every model names its "
        "stabilisation mode, that mode's parameters and their provenance. The mode is "
        "'none' where it assembles no transport term."
    )
    assert raised.value.rule == ("NUM-13", "§5.3.3")


@pytest.mark.parametrize("key", STABILISATION_KEYS[1:])
def test_num13_a_ladder_result_refuses_a_mapping_recorded_as_something_else(key: str) -> None:
    from nanopnp.solve.continuation import LadderResult

    recorded: dict[str, object] = {
        "stabilisation": "none",
        "stabilisation_parameters": {},
        "stabilisation_provenance": {"mode": "none", "terms": ""},
    }
    recorded[key] = "C_cw = 1"
    model = SimpleNamespace(name="probe", provenance=recorded)
    result = LadderResult(solution=SimpleNamespace(model=model), rungs=(), mesh={})
    with pytest.raises(InvalidValueError) as raised:
        getattr(result, key)
    assert str(raised.value) == (f"The model 'probe' records {key} as str, not a mapping.")
    assert raised.value.rule == ("NUM-13", "§5.3.3")
