"""VER-125 (e): the SI form of each unit the workbench shows that is not SI."""

from __future__ import annotations

import pytest

from nanopnp.core.constants import ELEMENTARY_CHARGE
from nanopnp.core.quantities import DISPLAY, UNITS, in_si

SI_ALREADY = {unit.symbol for unit in UNITS.values()} | {row.unit for row in DISPLAY.values()}


def test_ver125_e_a_unit_off_by_a_factor_reads_as_a_wrong_concentration_or_charge() -> None:
    assert in_si("M") == ("mol/m³", 1000.0)
    # A user's variable may declare each of these.
    for symbol, factor in {"mM": 1.0, "µM": 1e-3, "nM": 1e-6, "pM": 1e-9, "mol/l": 1e3}.items():
        assert in_si(symbol) == ("mol/m³", factor)
    assert in_si("mmol/l") == in_si("mM")
    assert in_si("nm³") == ("m³", 1e-27)
    assert in_si("e") == ("C", 1.602176634e-19)
    unit, factor = in_si("e/nm³") or ("", 0.0)
    assert unit == "C/m³"
    assert factor == pytest.approx(ELEMENTARY_CHARGE * 10**27, rel=1e-12)


@pytest.mark.parametrize("symbol", sorted(SI_ALREADY - {"M", "e", "nm³"}))
def test_ver125_e_an_si_unit_with_a_prefix_is_not_converted(symbol: str) -> None:
    assert in_si(symbol) is None
