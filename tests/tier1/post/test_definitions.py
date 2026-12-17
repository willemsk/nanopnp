"""VER-92 — a definition's arrays match the exact walk point by point; its check needs no value."""

from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

import numpy as np
import pytest

from nanopnp.io.variables import Variable
from nanopnp.post.definitions import DefinitionError, Definitions, check

UNITS = {
    "a": "nm",
    "b": "angstrom",
    "c": "mM",
    "d": "mol/m^3",
    "p": "mV",
    "q": "V",
    "n": "dimensionless",
    "t": "dimensionless",
}

# Each expression with a unit of its dimension (D7's fourteen).
WELL_CONDITIONED = {
    "a + b": "nm",
    "a*b/(a + 3*b)": "nm",
    "sqrt(a*a + b*b)": "nm",
    "(a/b)**2.5": "dimensionless",
    "a**3/b": "nm^2",
    "c/d + d/c": "dimensionless",
    "exp(-p/q) + log(1 + c/d)": "dimensionless",
    "abs(-a) + min(a, b, 2*a) + max(a, 3*b)": "nm",
    "n**t": "dimensionless",
    "exp(n)*log(1 + t)/sqrt(n)": "dimensionless",
    "a**-2*b**2": "dimensionless",
    "2.5e-3*a/(b + 1e-3*a)": "dimensionless",
    "(c*a**3)**(1/3)": "mol**(1/3)",
    "p*c*a/(q*d*b)": "dimensionless",
}

SPECIAL = (0.0, -0.0, 1.0, -1.0, 2.0, -8.0, 0.5, 1e308)

SPECIAL_EXPRESSIONS = (
    "1/n",
    "log(n)",
    "n**0.5",
    "n**-1",
    "1/(1/n)",
    "exp(700*t)*exp(700*t)",
    "n**t",
    "0*log(n)",
    "min(1/n, t)",
    "(1/n)**0",
    "1**(1/n)",
    "n/(n - t)",
    "sqrt(n)",
)


def _one(expression: str, unit: str) -> dict[str, Variable]:
    return {"e": Variable(expression=expression, unit=unit)}


def _exact(expression: str, unit: str, point: Mapping[str, float]) -> float | None:
    numbers = {name: (value, UNITS[name]) for name, value in point.items()}
    try:
        found = check(_one(expression, unit), {}, numbers)
    except DefinitionError:
        return None
    value = found.constant("e")
    assert value is not None
    return value


def _arrays(expression: str, unit: str, columns: Mapping[str, np.ndarray]) -> np.ndarray:
    found: Definitions = check(_one(expression, unit), {name: UNITS[name] for name in columns})
    return found.evaluate("e", lambda name: columns[name])


def test_ver92_arrays_match_the_exact_walk_point_by_point() -> None:
    # An array walk that reordered, rescaled or converted a unit wrongly drifts from the exact one.
    generator = np.random.default_rng(92)
    columns = {name: generator.uniform(0.5, 2.0, 128) for name in UNITS}
    for expression, unit in WELL_CONDITIONED.items():
        found = _arrays(expression, unit, columns)
        expected = [
            _exact(expression, unit, {name: float(columns[name][i]) for name in UNITS})
            for i in range(128)
        ]
        assert None not in expected, expression
        np.testing.assert_allclose(found, np.array(expected, dtype=float), rtol=1e-12, atol=0)


def test_ver92_an_array_is_nan_exactly_where_the_exact_walk_refuses() -> None:
    # A value the exact walk refuses must not read as a finite number: 1**nan and nan**0 are 1.
    pairs = [(n, t) for n in SPECIAL for t in SPECIAL]
    columns = {
        "n": np.array([n for n, _ in pairs]),
        "t": np.array([t for _, t in pairs]),
    }
    for expression in SPECIAL_EXPRESSIONS:
        found = _arrays(expression, "dimensionless", columns)
        for i, (n, t) in enumerate(pairs):
            expected = _exact(expression, "dimensionless", {"n": n, "t": t})
            if expected is None:
                assert np.isnan(found[i]), (expression, n, t, found[i])
            else:
                assert found[i] == pytest.approx(expected, rel=1e-12, abs=0), (expression, n, t)


def test_ver92_every_expression_the_check_passes_evaluates_without_a_refusal() -> None:
    # A computed exponent an ulp off its exact value must not give the array walk another unit.
    a = np.array([0.5, 1.0, 2.0])
    computed = {
        "0.1111*3": "0.3333",
        "0.0001*3": "0.0003",
        "2.0001*0.1": "0.20001",
        "1.1111*0.3": "0.33333",
        "s*0.1111": "0.3333",
        "k*0.1111": "0.3333",
        "0.7*3": "2.1",
        "1/3": "(1/3)",
    }
    for exponent, exact in computed.items():
        entries = {
            "k": Variable(value=3.0, unit="dimensionless"),
            "e": Variable(expression=f"a**({exponent}) + a**{exact}", unit=f"nm**{exact}"),
        }
        found = check(entries, {"a": "nm"}, {"s": (3.0, "dimensionless")})
        np.testing.assert_allclose(
            found.evaluate("e", {"a": a}.__getitem__),
            2 * a ** float(Fraction(exact.strip("()"))),
            rtol=1e-12,
            atol=0,
            err_msg=exponent,
        )


def test_ver92_the_check_refuses_with_no_field_value() -> None:
    # Each fault must be found before any value is read, naming the definition at fault.
    available = {"a": "nm", "p": "mV", "n": "dimensionless"}
    bad = {
        "'x' is not a field": _one("a + x", "nm"),
        "reserved": {"sqrt": Variable(expression="a", unit="nm")},
        "already": {"a": Variable(value=1.0, unit="nm")},
        "cycle": {
            "e": Variable(expression="f", unit="nm"),
            "f": Variable(expression="e", unit="nm"),
        },
        "different dimensions": _one("a + p", "nm"),
        "must be dimensionless": _one("exp(a)", "dimensionless"),
        "declared unit": _one("a", "V"),
        "exponent that varies": _one("a**n", "nm"),
        "divides by zero": _one("1/0", "dimensionless"),
        "too large for a float": _one("a**(1e200*1e200)", "nm"),
    }
    for reason, entries in bad.items():
        with pytest.raises(DefinitionError, match=rf"The definition '(e|sqrt|a)'.*{reason}"):
            check(entries, available)


def test_ver92_a_result_is_the_root_value_in_its_declared_unit() -> None:
    # An offset unit read as a scale alone would miss 273.15 K; a prefix would miss 10^3.
    generator = np.random.default_rng(7)
    columns = {
        "T": generator.uniform(300.0, 400.0, 64),
        "q": generator.uniform(0.5, 2.0, 64),
        "n": generator.uniform(0.5, 2.0, 64),
    }
    found = check(
        {
            "celsius": Variable(expression="T", unit="degC"),
            "millivolts": Variable(expression="q", unit="mV"),
            "percent": Variable(expression="n", unit="percent"),
        },
        {"T": "kelvin", "q": "volt", "n": "dimensionless"},
    )
    read = columns.__getitem__
    np.testing.assert_allclose(found.evaluate("celsius", read), columns["T"] - 273.15, rtol=1e-12)
    np.testing.assert_allclose(found.evaluate("millivolts", read), 1e3 * columns["q"], rtol=1e-12)
    np.testing.assert_allclose(found.evaluate("percent", read), 1e2 * columns["n"], rtol=1e-12)
