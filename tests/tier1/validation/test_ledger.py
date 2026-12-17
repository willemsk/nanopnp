"""FR-45's ledger: the stored measurements and the comparison each measuring test makes."""

from __future__ import annotations

from pathlib import Path

from nanopnp.validation.ledger import (
    LEDGER_SCHEMA,
    RECORD_COMMAND,
    LedgerFile,
    Measurement,
    compare,
    read_ledger,
    write_ledger,
)

TEST = "tests/tier2/materials/test_mms.py::test_ver18_second_order_fields_converge_at_third_order"


def _measurement(
    quantity: str = "phi error", value: float = 2.0e-6, **changes: object
) -> Measurement:
    fields: dict[str, object] = {
        "case": "VER-18",
        "test": TEST,
        "quantity": quantity,
        "kind": "error",
        "value": value,
        "limit": 1e-4,
    }
    return Measurement.model_validate({**fields, **changes})


def _stored(*measurements: Measurement) -> LedgerFile:
    return LedgerFile(
        schema=LEDGER_SCHEMA,
        environment="linux-x86_64/AVX512_SKX",
        commit="0" * 40,
        measurements=list(measurements),
    )


def test_fr45_a_value_within_a_tenth_of_the_stored_one_passes() -> None:
    stored = _stored(_measurement(value=2.0e-6))
    assert compare(stored, _measurement(value=2.19e-6), platform="linux") is None
    assert compare(stored, _measurement(value=1.81e-6), platform="linux") is None


def test_fr45_a_value_beyond_a_tenth_of_the_stored_one_fails_on_linux_alone() -> None:
    stored = _stored(_measurement(value=2.0e-6))
    message = compare(stored, _measurement(value=2.3e-6), platform="linux")
    assert message is not None
    assert RECORD_COMMAND in message
    assert compare(stored, _measurement(value=2.3e-6), platform="darwin") is None


def test_fr45_a_measurement_the_ledger_lacks_fails_off_linux_too() -> None:
    stored = _stored(_measurement(quantity="phi error"))
    for platform in ("linux", "darwin", "win32"):
        message = compare(stored, _measurement(quantity="u error"), platform=platform)
        assert message is not None
        assert RECORD_COMMAND in message


def test_fr45_a_moved_limit_case_or_kind_fails_off_linux_too() -> None:
    stored = _stored(_measurement())
    for change in ({"limit": 1e-3}, {"case": "VER-98"}, {"kind": "order"}):
        assert compare(stored, _measurement(**change), platform="darwin") is not None


def test_fr45_a_stored_value_at_round_off_is_not_compared() -> None:
    stored = _stored(_measurement(value=5e-8))
    assert compare(stored, _measurement(value=9e-8), platform="linux") is None


def test_fr45_the_ledger_is_written_sorted_and_reads_back(tmp_path: Path) -> None:
    later = _measurement(quantity="u error", case="VER-98")
    earlier = _measurement(quantity="phi error")
    path = tmp_path / "ledger.json"
    write_ledger(path, "linux-x86_64/X86_V3", "a" * 40, [later, earlier])
    read = read_ledger(path)
    assert read.measurements == [earlier, later]
    assert read.environment == "linux-x86_64/X86_V3"
    assert path.read_text(encoding="utf-8").endswith("}\n")
