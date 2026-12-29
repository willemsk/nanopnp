"""VER-32: each error resolves its exit code, and its fields survive a process boundary."""

from __future__ import annotations

import importlib
import pickle

import pytest
from pydantic import BaseModel, ValidationError, field_validator

from nanopnp.charge.fields import ChargeFieldError
from nanopnp.core.errors import (
    EXIT_CANCELLED,
    EXIT_CASE,
    EXIT_GATE,
    EXIT_UNEXPECTED,
    ComputedValueError,
    InvalidValueError,
    MissingFileError,
    NanopnpError,
    Refusal,
    RuledValueError,
    UnknownNameError,
    classify,
    refusal_of,
)
from nanopnp.geometry.contour import ContourGateError
from nanopnp.geometry.region import RegionGateError
from nanopnp.gui.workbench.selftest import PayloadError
from nanopnp.io.case import CaseValidationError, case_refusal
from nanopnp.io.store import StoreBusy
from nanopnp.mesh.generate import WallSizeGateError
from nanopnp.mesh.quality import MeshQualityError
from nanopnp.numerics.gates import GateViolationError
from nanopnp_dev.errors import error_classes
from nanopnp_dev.geometry import GeometryToleranceError

PLACE = {"case_paths": ("numerics.mesh.maxh_nm",), "file": "case.yaml"}


class _Model(BaseModel):
    value: int


def _validation_error() -> ValidationError:
    try:
        _Model(value="x")  # type: ignore[arg-type]
    except ValidationError as error:
        return error
    raise AssertionError("the model accepted a string")


def test_ver32_every_error_class_resolves_the_code_classify_gives() -> None:
    for error in error_classes(tools=True):
        if error.key == "nanopnp.core.errors:NanopnpError":
            continue
        klass = getattr(importlib.import_module(error.module), error.name)
        instance = klass.__new__(klass) if not issubclass(klass, OSError) else klass("x")
        assert error.exit_code is not None, error.key
        assert classify(instance) == error.exit_code, error.key


@pytest.mark.parametrize(
    ("error", "code"),
    [
        (InvalidValueError("x"), EXIT_CASE),
        (UnknownNameError("x"), EXIT_CASE),
        (MissingFileError("x"), EXIT_CASE),
        (ComputedValueError("x"), EXIT_GATE),
        (StoreBusy("x"), EXIT_GATE),
        (FileNotFoundError("x"), EXIT_CASE),
        (KeyboardInterrupt(), EXIT_CANCELLED),
        (ZeroDivisionError("x"), EXIT_UNEXPECTED),
    ],
)
def test_ver32_classify_reads_the_class_then_the_foreign_table(
    error: BaseException, code: int
) -> None:
    assert classify(error) == code


def test_ver32_pydantics_validation_error_exits_as_a_refused_case() -> None:
    assert classify(_validation_error()) == EXIT_CASE


def test_ver32_a_refusal_carries_an_errors_fields_or_a_foreign_errors_words() -> None:
    own = refusal_of(InvalidValueError("too fine", **PLACE))
    assert own == Refusal("InvalidValueError", "too fine", PLACE["case_paths"], "case.yaml", 3)
    assert str(own) == "case.yaml: too fine"
    foreign = refusal_of(ZeroDivisionError("division by zero"))
    assert foreign == Refusal("ZeroDivisionError", "division by zero", (), None, EXIT_UNEXPECTED)


def test_ver32_a_refusals_clause_rides_in_its_rule_field_never_in_its_words() -> None:
    error = InvalidValueError("Value > 0.", rule=("NUM-21",), **PLACE)
    assert refusal_of(error).rule == ("NUM-21",)
    assert "NUM-21" not in str(refusal_of(error))
    assert pickle.loads(pickle.dumps(error)).rule == ("NUM-21",)
    assert InvalidValueError("x").rule == ()


class _Ruled(BaseModel):
    ph: float
    edits: int

    @field_validator("ph", "edits")
    @classmethod
    def _positive(cls, value: float) -> float:
        if value <= 0:
            raise RuledValueError("Value > 0.", rule=("PHY-16", "NUM-21"))
        return value


def test_ver32_a_validators_clause_is_not_lost_on_the_way_to_the_case_refusal() -> None:
    try:
        _Ruled(ph=-1.0, edits=0)
    except ValidationError as error:
        refusal = case_refusal("case.yaml", error)
    else:
        raise AssertionError("the model accepted a negative value")
    assert refusal.rule == refusal_of(refusal).rule == ("PHY-16", "NUM-21")
    assert "PHY-16" not in str(refusal)
    assert refusal.case_paths == ("ph", "edits")


RULED = {"rule": ("NUM-17",), **PLACE}


@pytest.mark.parametrize(
    ("error", "own"),
    [
        (ChargeFieldError("charge-balance", "net charge", "membrane", **RULED), ()),
        (ContourGateError("closure", "1 nm", "0.1 nm", "at the rim", **RULED), ("FR-08",)),
        (RegionGateError("chord clearance", "0.1 nm", "0.2 nm", "at the rim", **RULED), ()),
        (PayloadError("pdb2pqr", ImportError("absent"), **RULED), ()),
        (WallSizeGateError("mean ratio", "2.0", "1.5", "on the wall", **RULED), ("FR-10",)),
        (MeshQualityError("sicn", "0.1", "element 3", "inverted", **RULED), ()),
        (GateViolationError("positivity", "c_Na", -1.0, **RULED), ()),
        (GeometryToleranceError("rim", "radius", "0.3", "0.2", "at z = 1", **RULED), ("VAL-05",)),
    ],
    ids=lambda value: type(value).__name__ if isinstance(value, Exception) else "",
)
def test_ver32_a_class_with_its_own_constructor_passes_the_clause_on_to_rule(
    error: NanopnpError, own: tuple[str, ...]
) -> None:
    # A rule given at the raise wins; the class's own, where it sets one, holds without it.
    assert error.rule == refusal_of(error).rule == ("NUM-17",)
    assert "NUM-17" not in str(error)
    assert set(own) <= set(type(error).rule)


@pytest.mark.parametrize(
    "error",
    [
        ChargeFieldError("charge-balance", "net charge", "membrane", **PLACE),
        ContourGateError(
            "closure", "1 nm", "0.1 nm", "at the rim", location_nm=(1.0, 2.0), **PLACE
        ),
        RegionGateError("chord clearance", "0.1 nm", "0.2 nm", "at the rim", **PLACE),
        PayloadError("pdb2pqr", ImportError("absent"), **PLACE),
        CaseValidationError("2 problems in the case document", None, **PLACE),
        WallSizeGateError("mean ratio", "2.0", "1.5", "on the wall", **PLACE),
        MeshQualityError("sicn", "0.1", "element 3", "inverted", **PLACE),
        GateViolationError("positivity", "c_Na", -1.0, (1.0, 2.0), detail="at rung 2", **PLACE),
        GeometryToleranceError("rim", "radius", "0.3 nm", "0.2 nm", "at z = 1 nm", **PLACE),
        MissingFileError("no such file", **PLACE),
        UnknownNameError("no such stage", **PLACE),
    ],
    ids=lambda error: type(error).__name__,
)
def test_ver32_an_error_pickled_and_loaded_keeps_its_class_fields_and_words(
    error: NanopnpError,
) -> None:
    loaded = pickle.loads(pickle.dumps(error))
    assert type(loaded) is type(error)
    assert loaded.case_paths == error.case_paths == PLACE["case_paths"]
    assert loaded.file == error.file == "case.yaml"
    assert loaded.message == error.message
    assert str(loaded) == str(error) == f"case.yaml: {error.message}"
    assert vars(loaded) == vars(error)
