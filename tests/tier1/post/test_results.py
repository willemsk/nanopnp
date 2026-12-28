"""VER-92 — a definition reads a walked run's fields; the sampled flux sums to the current."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.api.results import RunData
from nanopnp.core.constants import FARADAY
from nanopnp.core.errors import InvalidValueError
from nanopnp.io.store import Store
from nanopnp.io.variables import Variable
from nanopnp.post.definitions import for_fields
from nanopnp.post.fields import SolutionFields

SPECIES = {"Na+": "Na", "Cl-": "Cl"}

LENGTH = {"L": Variable(value=1.0, unit="nm")}


@pytest.fixture(scope="module")
def walked(
    cylindrical_pore_case: Path, tmp_path_factory: pytest.TempPathFactory
) -> tuple[RunData, SolutionFields | None]:
    store = tmp_path_factory.mktemp("results") / "store"
    result = Session(Store(store)).run(Case.load(cylindrical_pore_case))
    data = RunData.open(result.directory)
    before = data.fields()
    data.write_fields()
    return data, before


def _box_points(fields: SolutionFields, count: int) -> tuple[np.ndarray, np.ndarray]:
    points_nm = fields.whole[0] * 1e9
    generator = np.random.default_rng(92)
    r = generator.uniform(points_nm[:, 0].min(), points_nm[:, 0].max(), count)
    z = generator.uniform(points_nm[:, 1].min(), points_nm[:, 1].max(), count)
    return r, z


def _same(actual: np.ndarray, expected: np.ndarray) -> None:
    np.testing.assert_array_equal(np.isnan(actual), np.isnan(expected))
    held = ~np.isnan(expected)
    assert held.any()
    np.testing.assert_allclose(actual[held], expected[held], rtol=1e-12, atol=0.0)


def test_ver92_a_definition_at_points_is_the_same_arithmetic_on_the_reads(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    data, before = walked
    assert before is None
    fields = data.fields()
    assert fields is not None
    located = fields.locate(*_box_points(fields, 10_000))
    definitions = data.definitions({"scaled": Variable(expression="phi*r/L", unit="mV"), **LENGTH})

    u_r, u_z = located.read("u_m_s", 0), located.read("u_m_s", 1)
    _same(definitions.at("speed", located), np.hypot(u_r, u_z))
    sodium, chloride = located.read("c_Na+_mol_m3"), located.read("c_Cl-_mol_m3")
    _same(definitions.at("space_charge", located), FARADAY * (sodium - chloride))
    _same(
        definitions.at("scaled", located),
        1e3 * located.read("phi_V") * located.points_nm[:, 0],
    )
    # The membrane holds the potential and no fluid field.
    assert np.isnan(sodium).any()
    assert np.isfinite(located.read("phi_V")[np.isnan(sodium)]).any()


def test_ver92_a_study_variable_is_read_unless_a_name_hides_it(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    data, _ = walked
    fields = data.fields()
    assert fields is not None
    located = fields.locate(*_box_points(fields, 1_000))
    study = {"L": Variable(value=2.0, unit="nm"), "r": Variable(value=5.0, unit="nm")}
    scaled = {"scaled": Variable(expression="phi*r/L", unit="V")}

    definitions = for_fields(fields, scaled, variables=study)
    assert definitions.hidden == ("r",)
    _same(
        definitions.at("scaled", located),
        located.read("phi_V") * located.points_nm[:, 0] / 2.0,
    )

    shadowed = for_fields(fields, {**scaled, **LENGTH}, variables=study)
    assert shadowed.hidden == ("L", "r")
    _same(shadowed.at("scaled", located), located.read("phi_V") * located.points_nm[:, 0])


def test_ver92_the_sampled_current_density_sums_to_each_species_current(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    data, _ = walked
    fields = data.fields()
    assert fields is not None
    count, radius_nm = 4_000, 2.0
    step_nm = radius_nm / count
    r_nm = (np.arange(count) + 0.5) * step_nm
    located = fields.locate(r_nm, np.zeros(count))
    entries = {
        f"axial_{symbol}": Variable(expression=f"j_{symbol}_z", unit="A/m^2")
        for symbol in SPECIES.values()
    }
    definitions = data.definitions(entries)
    currents = data.record.quantities["currents_A"]
    assert isinstance(currents, dict)

    for species, symbol in SPECIES.items():
        axial = definitions.at(f"axial_{symbol}", located)
        total_A = float(np.sum(axial * 2.0 * np.pi * r_nm * step_nm)) * 1e-18
        recorded = currents[species]
        assert isinstance(recorded, float)
        assert total_A == pytest.approx(recorded, rel=1e-3)

        key = f"j_{species}_A_m2"
        _same(
            definitions.at(f"j_{symbol}", located),
            np.hypot(located.read(key, 0), located.read(key, 1)),
        )
        for name in (f"j_{symbol}", f"j_{symbol}_r", f"j_{symbol}_z"):
            description = definitions.description(name)
            assert description is not None
            assert "wall" in description


def test_ver114_d_the_current_through_each_section_between_the_faces_is_the_runs_current(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    # Two bands' psi differ by a test function of the converged residual, so each section's
    # current is the recorded one to what Newton left; the cross-section sum of the sampled
    # density (VER-92 (g)) is 1.6e-4 off and would fail.
    data, _ = walked
    found = data.section_currents()
    recorded = data.record.quantities
    species = recorded["currents_A"]
    largest = max(abs(value) for value in species.values())
    lower, upper = found.span_nm
    assert len(found.z_nm) == 9
    assert np.all((found.z_nm > lower) & (found.z_nm < upper))
    assert set(found.currents_A) == set(species)
    for name, value in species.items():
        assert np.max(np.abs(found.currents_A[name] - value)) < 1e-6 * largest
    assert np.max(np.abs(found.total_A - recorded["current_A"])) < 1e-6 * largest
    departure = found.departure(recorded)
    assert departure is not None and departure < 1e-6


def test_ver130_the_terms_of_each_sections_current_come_only_where_asked_for(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    # The last answers are kept: a plain one served in place of one by term holds no term.
    data, _ = walked
    plain = data.section_currents()
    found = data.section_currents(by_term=True)
    assert plain.terms_A is None and data.section_currents().terms_A is None
    assert found.terms_A is not None and set(found.terms_A) == set(plain.currents_A)
    for name, terms in found.terms_A.items():
        assert {"Diffusion", "Migration"} <= set(terms)
        largest = max(float(np.max(np.abs(values))) for values in terms.values())
        gap = np.max(np.abs(sum(terms.values()) - plain.currents_A[name]))
        assert gap <= 1e-10 * largest
    # With no section, each species keeps its key, as in the plain answer.
    empty = data.section_currents([], by_term=True)
    assert empty.total_A.shape == (0,)
    assert {name: values.shape for name, values in empty.currents_A.items()} == dict.fromkeys(
        data.section_currents([]).currents_A, (0,)
    )


def test_ver114_d_a_section_at_a_face_or_beyond_it_is_refused_naming_the_span(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    # Unchecked, a band beyond a face reads 9.8% off: the indicator no longer separates the
    # electrodes.
    data, _ = walked
    lower, upper = data.section_currents().span_nm
    for z_nm in (upper, upper + 0.5):
        with pytest.raises(InvalidValueError, match="between the membrane's faces") as refused:
            data.section_currents([z_nm])
        assert f"{lower:.4g}" in refused.value.message
