"""VER-92 — a definition reads a walked run's fields; the sampled flux sums to the current."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import numpy as np
import pytest

from nanopnp import Case, Session
from nanopnp.api.results import RunData
from nanopnp.core.constants import FARADAY
from nanopnp.io.store import Store
from nanopnp.io.variables import Variable
from nanopnp.post.definitions import for_fields
from nanopnp.post.fields import FIELDS_FILENAME, SolutionFields, write_solution_fields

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


def test_ver92_a_fields_file_without_the_current_densities_is_written_again(
    walked: tuple[RunData, SolutionFields | None],
) -> None:
    data, _ = walked
    fields = data.fields()
    assert fields is not None
    points, cells, held = fields.fluid
    older = dataclasses.replace(
        fields,
        fluid=(points, cells, {key: value for key, value in held.items() if key[0] != "j"}),
        info={key: info for key, info in fields.info.items() if key[0] != "j"},
    )
    solve = data.record.artefacts["solve"].hash
    write_solution_fields(older, data.directory / FIELDS_FILENAME, solve=solve)

    assert data.fields() is None
    written = data.fields(write=True)
    assert written is not None
    assert {"j_Na+_A_m2", "j_Cl-_A_m2"} <= set(written.fluid[2])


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
