"""VER-90: the quantity catalogue gives each key suffix one unit, as pint reads it and as shown."""

from __future__ import annotations

import pint
import pytest

from nanopnp.core.quantities import DISPLAY, FIELDS, UNITS, plain, quantity, shown, unit_of

REL = 1e-12

# The SI unit of each display kind, written out here as the oracle of its factor.
SI_OF_KIND = {
    "length": "meter",
    "concentration": "mole / meter ** 3",
    "potential": "volt",
    "velocity": "meter / second",
    "pressure": "pascal",
    "charge_density": "coulomb / meter ** 3",
    "density": "dimensionless",
    "current": "ampere",
    "conductance": "siemens",
    "flow": "meter ** 3 / second",
    "flow_per_volt": "meter ** 3 / volt / second",
    "force": "newton",
}

# The tables the catalogue replaced, as they stood before WP7.03.
FIELDS_UNITS = {
    "_mol_m3": "mol/m³",
    "_C_m3": "C/m³",
    "_m_s": "m/s",
    "_Pa": "Pa",
    "_nm": "nm",
    "_V": "V",
}
QOI_UNITS = {
    "_m3_s": "flow",
    "_A": "current",
    "_S": "conductance",
    "_V": "potential",
    "_N": "force",
    "_nm": "length",
}
SUFFIX_UNITS = {
    "_C_m2": "coulomb / meter ** 2",
    "_nm": "nanometer",
    "_ns": "nanosecond",
    "_V": "volt",
    "_M": "molar",
    "_K": "kelvin",
    "_e": "elementary_charge",
}
COMSOL_UNITS = {"_V": "V", "_mol_m3": "mol/m^3", "_m_s": "m/s", "_Pa": "Pa"}
STUDY_UNITS = {"V": "volt", "A": "ampere", "S": "siemens"}
OLD_DISPLAY = {
    "length": ("nm", 1e9),
    "concentration": ("M", 1e-3),
    "potential": ("mV", 1e3),
    "velocity": ("µm/s", 1e6),
    "pressure": ("Pa", 1.0),
    "charge_density": ("C/m³", 1.0),
    "density": ("1", 1.0),
    "current": ("nA", 1e9),
    "conductance": ("nS", 1e9),
    "flow": ("µm³/s", 1e18),
    "force": ("pN", 1e12),
}
# The display kinds added since: the water conductance's, from WP12.02.
ADDED_DISPLAY = {"flow_per_volt": ("µm³/(V s)", 1e18)}
# (name, label, alias, domain, the unit post.fields.field_unit gave)
OLD_FIELDS = (
    ("phi_V", "potential φ", "potential", "whole", "V"),
    ("potential", "potential φ", "potential", "whole", "V"),
    ("u_r", "radial velocity u_r", "u_r", "fluid", "m/s"),
    ("u_z", "axial velocity u_z", "u_z", "fluid", "m/s"),
    ("p_Pa", "pressure p", None, "fluid", "Pa"),
    ("c_Na_mol_m3", "Na concentration", None, "fluid", "mol/m³"),
    ("c_Cl_mol_m3", "Cl concentration", None, "fluid", "mol/m³"),
)


@pytest.fixture(scope="module")
def registry() -> pint.UnitRegistry:
    return pint.UnitRegistry()


def test_ver90_each_units_pint_text_is_the_unit_its_symbol_names(
    registry: pint.UnitRegistry,
) -> None:
    for suffix, unit in UNITS.items():
        assert unit.suffix == suffix
        one = registry.Quantity(1.0, unit.pint)
        named = registry.parse_expression(plain(unit.symbol))
        assert one.dimensionality == named.dimensionality, suffix
        assert one.to(named.units).magnitude == pytest.approx(1.0 / named.magnitude, rel=REL), (
            suffix
        )
        if unit.kind is not None:
            assert (
                one.dimensionality == registry.Quantity(1.0, SI_OF_KIND[unit.kind]).dimensionality
            )


def test_ver90_each_display_factor_is_pints_conversion_from_si(registry: pint.UnitRegistry) -> None:
    assert set(DISPLAY) == set(SI_OF_KIND)
    for kind, display in DISPLAY.items():
        factor = registry.Quantity(1.0, SI_OF_KIND[kind]).to(plain(display.unit)).magnitude
        assert display.per_SI == pytest.approx(factor, rel=REL), kind


def test_ver90_a_value_is_shown_converted_from_its_own_unit(registry: pint.UnitRegistry) -> None:
    for suffix, unit in UNITS.items():
        symbol, factor = shown(unit)
        converted = registry.Quantity(1.0, unit.pint).to(plain(symbol)).magnitude
        assert factor == pytest.approx(converted, rel=REL), suffix


def test_ver90_every_suffix_of_the_replaced_tables_resolves_as_before() -> None:
    for table, read in (
        (FIELDS_UNITS, lambda found: found.symbol),
        (QOI_UNITS, lambda found: found.kind),
        (SUFFIX_UNITS, lambda found: found.pint),
        (COMSOL_UNITS, lambda found: plain(found.symbol)),
    ):
        for suffix, expected in table.items():
            found = unit_of(f"x{suffix}")
            assert found is not None and read(found) == expected, suffix
    for last, name in STUDY_UNITS.items():
        found = unit_of(f"x_{last}")
        assert found is not None and found.pint == name
    assert {kind: (d.unit, d.per_SI) for kind, d in DISPLAY.items()} == (
        OLD_DISPLAY | ADDED_DISPLAY
    )
    assert unit_of("conductance_nS_per") is None
    assert unit_of("volume_flow_m3_s") is UNITS["_m3_s"]


def test_ver90_every_solved_field_keeps_its_label_alias_and_domain() -> None:
    for name, label, alias, domain, symbol in OLD_FIELDS:
        found = quantity(name)
        assert (found.label, found.alias, found.domain) == (label, alias, domain), name
        assert found.unit is not None and found.unit.symbol == symbol, name
    assert {field.alias for field in FIELDS} == {"potential", "u_r", "u_z", None}
    vector = quantity("u_m_s")
    assert (vector.label, vector.component, vector.domain) == ("u_m_s", None, "fluid")
    other = quantity("current_A")
    assert (other.label, other.domain, other.unit) == ("current_A", "run", UNITS["_A"])


def test_ver90_the_views_read_as_the_tables_they_replaced() -> None:
    import nanopnp.plot.data as plot_data
    from nanopnp.io.variables import SUFFIX_UNITS as VARIABLE_SUFFIXES
    from nanopnp.post.fields import field_unit, quantity_name
    from nanopnp.validation import comsol

    for suffix, symbol in FIELDS_UNITS.items():
        assert field_unit(f"x{suffix}") == symbol, suffix
    for name, label, _, _, symbol in OLD_FIELDS:
        assert field_unit(name) == symbol, name
        assert quantity_name(name) == label, name
    assert plot_data.DISPLAY is DISPLAY
    assert VARIABLE_SUFFIXES == SUFFIX_UNITS
    assert {
        "_V": comsol.POTENTIAL_UNIT,
        "_mol_m3": comsol.CONCENTRATION_UNIT,
        "_m_s": comsol.VELOCITY_UNIT,
        "_Pa": comsol.PRESSURE_UNIT,
    } == COMSOL_UNITS
